import csv # Import built-in CSV reader module (اسْتَوْرِدْ وَحْدَةَ قِرَاءَةِ مَلَفَّاتِ CSV المُدْمَجَةَ)
import json # Import built-in JSON parser module (اسْتَوْرِدْ وَحْدَةَ تَحْلِيلِ بَيَانَاتِ JSON المُدْمَجَةَ)
from datetime import datetime # Import datetime to parse and validate timestamps (اسْتَوْرِدْ datetime لِتَحْلِيلِ الطَّوَابِعِ الزَّمَنِيَّةِ وَالتَّحَقُّقِ مِنْهَا)
from pathlib import Path # Import Path to handle file paths and extensions cleanly (اسْتَوْرِدْ Path لِلتَّعَامُلِ مَعَ مَسَارَاتِ المَلَفَّاتِ وَامْتِدَادَاتِهَا بِشَكْلٍ نَظِيفٍ)
from typing import Any # Import Any type hint for flexible raw dictionaries (اسْتَوْرِدْ تَلْمِيحَ النَّوْعِ Any لِلْقَوَامِيسِ الخَامِ المَرِنَةِ)

from django.db import transaction # Import transaction to ensure database writes stay consistent (اسْتَوْرِدْ transaction لِضَمَانِ تَنَاسُقِ عَمَلِيَّاتِ الكِتَابَةِ فِي قَاعِدَةِ البَيَانَاتِ)
from django.utils import timezone # Import Django timezone utilities for aware timestamps (اسْتَوْرِدْ أَدَوَاتِ المِنْطَقَةِ الزَّمَنِيَّةِ فِي دِجَانْغُو لِلطَّوَابِعِ الزَّمَنِيَّةِ الدَّقِيقَةِ)

from ingestion.models import CleanedRecord, IngestionBatch, RawRecord # Import our three database models (اسْتَوْرِدْ نَمَاذِجَ قَاعِدَةِ البَيَانَاتِ الثَّلَاثَةَ الخَاصَّةَ بِنَا)


def validate_and_clean_row(raw_data: dict[str, Any]) -> dict[str, Any]: # Define function that validates one raw dictionary and returns clean typed values (عَرِّفْ دَالَّةً تَتَحَقَّقُ مِنْ قَامُوسٍ خَامٍ وَاحِدٍ وَتُرْجِعُ قِيَمًا مُنَظَّفَةً وَمُحَدَّدَةَ النَّوْعِ)
    entity_id = str(raw_data.get("entity_id", "")).strip() # Read entity_id, convert to text, and remove outer spaces (اقْرَأْ entity_id وَحَوِّلْهُ إِلَى نَصٍّ وَأَزِلِ المَسَافَاتِ الخَارِجِيَّةَ)
    if not entity_id: # Check if entity_id is empty after stripping spaces (تَحَقَّقْ مَا إِذَا كَانَ entity_id فَارِغًا بَعْدَ إِزَالَةِ المَسَافَاتِ)
        raise ValueError("Missing or empty entity_id") # Stop and raise error if entity_id is missing (تَوَقَّفْ وَأَثِرْ خَطَأً إِذَا كَانَ entity_id مَفْقُودًا)

    raw_metric = raw_data.get("metric_value") # Extract raw metric_value from the input dictionary (اسْتَخْرِجْ قِيمَةَ metric_value الخَامَ مِنْ قَامُوسِ الإِدْخَالِ)
    if raw_metric in (None, ""): # Check if metric_value is None or an empty string (تَحَقَّقْ مَا إِذَا كَانَ metric_value فَارِغًا أَوْ غَيْرَ مَوْجُودٍ)
        raise ValueError("Missing metric_value") # Stop and raise error if metric_value is missing (تَوَقَّفْ وَأَثِرْ خَطَأً إِذَا كَانَ metric_value مَفْقُودًا)
    try: # Start protected block to convert metric_value to a float number (ابْدَأْ كُتْلَةً مَحْمِيَّةً لِتَحْوِيلِ metric_value إِلَى رَقْمٍ عَشْرِيٍّ)
        metric_value = float(raw_metric) # Convert raw metric_value to a floating-point number (حَوِّلْ metric_value الخَامَ إِلَى رَقْمٍ عَشْرِيٍّ)
    except (TypeError, ValueError) as exc: # Catch error if value is text like "abc" instead of a number (الْتَقِطِ الخَطَأَ إِذَا كَانَتِ القِيمَةُ نَصًّا مِثْلَ "abc" بَدَلًا مِنْ رَقْمٍ)
        raise ValueError(f"Invalid metric_value: {raw_metric}") from exc # Raise clear validation message explaining the bad number (أَثِرْ رِسَالَةَ تَحَقُّقٍ وَاضِحَةً تَشْرَحُ الرَّقْمَ غَيْرَ الصَّالِحِ)

    if metric_value < 0: # Check business rule: negative measurements are invalid (تَحَقَّقْ مِنْ قَاعِدَةِ العَمَلِ: القِيَاسَاتُ السَّالِبَةُ غَيْرُ صَالِحَةٍ)
        raise ValueError(f"Negative metric_value not allowed: {metric_value}") # Raise error when metric_value is below zero (أَثِرْ خَطَأً عِنْدَمَا تَكُونُ قِيمَةُ metric_value أَقَلَّ مِنَ الصِّفْرِ)

    category = str(raw_data.get("category", "")).strip().lower() # Read category, trim spaces, and standardize to lowercase (اقْرَأِ الفِئَةَ وَأَزِلِ المَسَافَاتِ وَوَحِّدْهَا إِلَى أَحْرُفٍ صَغِيرَةٍ)
    if not category: # Check if category is empty after cleaning (تَحَقَّقْ مَا إِذَا كَانَتِ الفِئَةُ فَارِغَةً بَعْدَ التَّنْظِيفِ)
        raise ValueError("Missing or empty category") # Raise error if category is missing (أَثِرْ خَطَأً إِذَا كَانَتِ الفِئَةُ مَفْقُودَةً)

    raw_timestamp = str(raw_data.get("recorded_at", "")).strip() # Read recorded_at timestamp string and trim spaces (اقْرَأْ نَصَّ الطَّابِعِ الزَّمَنِيِّ recorded_at وَأَزِلِ المَسَافَاتِ)
    if not raw_timestamp: # Check if timestamp is missing (تَحَقَّقْ مَا إِذَا كَانَ الطَّابِعُ الزَّمَنِيُّ مَفْقُودًا)
        raise ValueError("Missing recorded_at timestamp") # Raise error if timestamp is empty (أَثِرْ خَطَأً إِذَا كَانَ الطَّابِعُ الزَّمَنِيُّ فَارِغًا)
    try: # Start protected block to parse ISO-8601 timestamp (ابْدَأْ كُتْلَةً مَحْمِيَّةً لِتَحْلِيلِ الطَّابِعِ الزَّمَنِيِّ بِصِيغَةِ ISO)
        parsed_dt = datetime.fromisoformat(raw_timestamp) # Parse string like "2026-12-09T10:30:00" into datetime object (حَلِّلِ النَّصَّ إِلَى كَائِنِ تَارِيخٍ وَوَقْتٍ)
    except ValueError as exc: # Catch error if date format is broken (الْتَقِطِ الخَطَأَ إِذَا كَانَتْ صِيغَةُ التَّارِيخِ غَيْرَ صَحِيحَةٍ)
        raise ValueError(f"Invalid ISO timestamp: {raw_timestamp}") from exc # Raise clear validation error for bad timestamp (أَثِرْ خَطَأَ تَحَقُّقٍ وَاضِحًا لِلطَّابِعِ الزَّمَنِيِّ غَيْرِ الصَّالِحِ)

    if timezone.is_naive(parsed_dt): # Check if parsed datetime lacks timezone info (تَحَقَّقْ مَا إِذَا كَانَ التَّارِيخُ المُحَلَّلُ يَفْتَقِرُ إِلَى مَعْلُومَاتِ المِنْطَقَةِ الزَّمَنِيَّةِ)
        parsed_dt = timezone.make_aware(parsed_dt, timezone.utc) # Attach UTC timezone so Django stores aware datetime safely (أَرْفِقِ المِنْطَقَةَ الزَّمَنِيَّةَ UTC لِيَحْفَظَ دِجَانْغُو التَّارِيخَ بِأَمَانٍ)

    return { # Return dictionary of clean, typed fields ready for CleanedRecord (أَرْجِعْ قَامُوسَ الحُقُولِ المُنَظَّفَةِ الجَاهِزَةِ لِـ CleanedRecord)
        "entity_id": entity_id, # Clean entity identifier string (مُعَرِّفُ الكِيَانِ النَّصِّيُّ المُنَظَّفُ)
        "metric_value": metric_value, # Clean float measurement (القِيَاسُ الرَّقْمِيُّ العَشْرِيُّ المُنَظَّفُ)
        "category": category, # Normalized lowercase category string (نَصُّ الفِئَةِ المُوَحَّدُ بِأَحْرُفٍ صَغِيرَةٍ)
        "recorded_at": parsed_dt, # Timezone-aware datetime object (كَائِنُ التَّارِيخِ وَالوَقْتِ مَعَ المِنْطَقَةِ الزَّمَنِيَّةِ)
    } # Close returned dictionary (أَغْلِقِ القَامُوسَ المُعَادَ)