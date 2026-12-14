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
        parsed_dt = timezone.make_aware(parsed_dt, timezone.UTC) # Attach UTC timezone so Django stores aware datetime safely (أَرْفِقِ المِنْطَقَةَ الزَّمَنِيَّةَ UTC لِيَحْفَظَ دِجَانْغُو التَّارِيخَ بِأَمَانٍ)

    return { # Return dictionary of clean, typed fields ready for CleanedRecord (أَرْجِعْ قَامُوسَ الحُقُولِ المُنَظَّفَةِ الجَاهِزَةِ لِـ CleanedRecord)
        "entity_id": entity_id, # Clean entity identifier string (مُعَرِّفُ الكِيَانِ النَّصِّيُّ المُنَظَّفُ)
        "metric_value": metric_value, # Clean float measurement (القِيَاسُ الرَّقْمِيُّ العَشْرِيُّ المُنَظَّفُ)
        "category": category, # Normalized lowercase category string (نَصُّ الفِئَةِ المُوَحَّدُ بِأَحْرُفٍ صَغِيرَةٍ)
        "recorded_at": parsed_dt, # Timezone-aware datetime object (كَائِنُ التَّارِيخِ وَالوَقْتِ مَعَ المِنْطَقَةِ الزَّمَنِيَّةِ)
    } # Close returned dictionary (أَغْلِقِ القَامُوسَ المُعَادَ)


def load_rows_from_file(file_path: Path) -> list[dict[str, Any]]: # Define helper function to read rows from CSV or JSON file (عَرِّفْ دَالَّةً مُسَاعِدَةً لِقِرَاءَةِ الصُّفُوفِ مِنْ مَلَفِّ CSV أَوْ JSON)
    suffix = file_path.suffix.lower() # Get file extension in lowercase like ".csv" or ".json" (احْصُلْ عَلَى امْتِدَادِ المَلَفِّ بِأَحْرُفٍ صَغِيرَةٍ مِثْلَ ".csv" أَوْ ".json")
    if suffix == ".csv": # Check if file is a CSV file (تَحَقَّقْ مَا إِذَا كَانَ المَلَفُّ مِنْ نَوْعِ CSV)
        with file_path.open("r", encoding="utf-8") as handle: # Open CSV file safely with UTF-8 encoding (افْتَحْ مَلَفَّ CSV بِأَمَانٍ بِتَرْمِيزِ UTF-8)
            return list(csv.DictReader(handle)) # Read each CSV row as a dictionary using column headers as keys (اقْرَأْ كُلَّ صَفِّ CSV كَقَامُوسٍ يَسْتَخْدِمُ عَنَاوِينَ الأَعْمِدَةِ كَمَفَاتِيحَ)
    if suffix == ".json": # Check if file is a JSON file (تَحَقَّقْ مَا إِذَا كَانَ المَلَفُّ مِنْ نَوْعِ JSON)
        with file_path.open("r", encoding="utf-8") as handle: # Open JSON file safely with UTF-8 encoding (افْتَحْ مَلَفَّ JSON بِأَمَانٍ بِتَرْمِيزِ UTF-8)
            data = json.load(handle) # Parse JSON file content into Python objects (حَلِّلْ مُحْتَوَى مَلَفِّ JSON إِلَى كَائِنَاتِ بَايْثُونَ)
        if not isinstance(data, list): # Ensure top-level JSON structure is a list of record objects (تَأَكَّدْ أَنَّ بِنْيَةَ JSON العُلْيَا هِيَ قَائِمَةٌ مِنْ كَائِنَاتِ السِّجِلَّاتِ)
            raise ValueError("JSON root must be a list of objects") # Raise error if JSON root is not a list (أَثِرْ خَطَأً إِذَا لَمْ يَكُنْ جِذْرُ JSON قَائِمَةً)
        return data # Return list of record dictionaries (أَرْجِعْ قَائِمَةَ قَوَامِيسِ السِّجِلَّاتِ)
    raise ValueError(f"Unsupported file format: {suffix}") # Raise error for unsupported extensions like .txt or .xlsx (أَثِرْ خَطَأً لِلِامْتِدَادَاتِ غَيْرِ المَدْعُومَةِ مِثْلَ .txt أَوْ .xlsx)


def run_ingestion_pipeline(file_path: Path) -> IngestionBatch: # Define main pipeline orchestrator function taking a file path (عَرِّفِ الدَّالَّةَ الرَّئِيسِيَّةَ المُدِيرَةَ لِخَطِّ المُعَالَجَةِ الَّتِي تَأْخُذُ مَسَارَ مَلَفٍّ)
    batch = IngestionBatch.objects.create(source_name=file_path.name) # Create initial batch record in database with PENDING status (أَنْشِئْ سِجِلَّ دُفْعَةٍ أَوَّلِيًّا فِي قَاعِدَةِ البَيَانَاتِ بِحَالَةِ PENDING)
    try: # Start try block so any fatal file-reading error marks batch FAILED (ابْدَأْ كُتْلَةَ try لِكَيْ يُسَجِّلَ أَيُّ خَطَأٍ جَسِيمٍ فِي قِرَاءَةِ المَلَفِّ الدُّفْعَةَ كَـ FAILED)
        rows = load_rows_from_file(file_path) # Load list of raw record dictionaries from disk (حَمِّلْ قَائِمَةَ قَوَامِيسِ السِّجِلَّاتِ الخَامِ مِنَ القُرْصِ)
        valid_count = 0 # Initialize counter for valid rows (هَيِّئْ عَدَّادًا لِلصُّفُوفِ الصَّالِحَةِ)
        invalid_count = 0 # Initialize counter for invalid rows (هَيِّئْ عَدَّادًا لِلصُّفُوفِ غَيْرِ الصَّالِحَةِ)

        with transaction.atomic(): # Wrap row processing in one database transaction for speed and safety (غَلِّفْ مُعَالَجَةَ الصُّفُوفِ فِي مُعَامَلَةِ قَاعِدَةِ بَيَانَاتٍ وَاحِدَةٍ لِلسُّرْعَةِ وَالأَمَانِ)
            for idx, raw_row in enumerate(rows, start=1): # Loop over every row with 1-based row number (مُرَّ عَلَى كُلِّ صَفٍّ مَعَ رَقْمِ صَفٍّ يَبْدَأُ مِنْ 1)
                raw_record = RawRecord.objects.create( # Save immutable raw row first before attempting cleaning (احْفَظِ الصَّفَّ الخَامَ غَيْرَ القَابِلِ لِلتَّعْدِيلِ أَوَّلًا قَبْلَ مُحَاوَلَةِ التَّنْظِيفِ)
                    batch=batch, # Link raw record to current batch (ارْبِطِ السِّجِلَّ الخَامَ بِالدُّفْعَةِ الحَالِيَّةِ)
                    row_number=idx, # Record row position in file (سَجِّلْ مَوْقِعَ الصَّفِّ فِي المَلَفِّ)
                    payload=raw_row, # Store original dictionary as JSON (احْفَظِ القَامُوسَ الأَصْلِيَّ بِصِيغَةِ JSON)
                ) # Finish creating RawRecord (أَنْهِ إِنْشَاءَ RawRecord)
                try: # Start row-level validation block so one bad row does not crash the batch (ابْدَأْ كُتْلَةَ التَّحَقُّقِ عَلَى مُسْتَوَى الصَّفِّ حَتَّى لَا يُسْقِطَ صَفٌّ سَيِّئٌ الدُّفْعَةَ بِأَكْمَلِهَا)
                    cleaned_data = validate_and_clean_row(raw_row) # Validate and transform raw row fields (تَحَقَّقْ مِنْ حُقُولِ الصَّفِّ الخَامِ وَحَوِّلْهَا)
                    CleanedRecord.objects.create( # Insert validated record into CleanedRecord table (أَدْرِجِ السِّجِلَّ المُتَحَقَّقَ مِنْهُ فِي جَدْوَلِ CleanedRecord)
                        batch=batch, # Link cleaned record to current batch (ارْبِطِ السِّجِلَّ المُنَظَّفَ بِالدُّفْعَةِ الحَالِيَّةِ)
                        raw_record=raw_record, # Link cleaned record to its source raw record (ارْبِطِ السِّجِلَّ المُنَظَّفَ بِسِجِلِّهِ الخَامِ المَصْدَرِيِّ)
                        **cleaned_data, # Unpack entity_id, metric_value, category, and recorded_at fields (فُكَّ حُقُولَ entity_id وَ metric_value وَ category وَ recorded_at)
                    ) # Finish creating CleanedRecord (أَنْهِ إِنْشَاءَ CleanedRecord)
                    raw_record.is_valid = True # Mark raw record as valid (عَلِّمِ السِّجِلَّ الخَامَ كَصَالِحٍ)
                    raw_record.save(update_fields=["is_valid"]) # Update only is_valid column in database (حَدِّثْ عَمُودَ is_valid فَقَطْ فِي قَاعِدَةِ البَيَانَاتِ)
                    valid_count += 1 # Increment valid row counter (زِدْ عَدَّادَ الصُّفُوفِ الصَّالِحَةِ بِوَاحِدٍ)
                except ValueError as err: # Catch validation errors for this specific row (الْتَقِطْ أَخْطَاءَ التَّحَقُّقِ لِهَذَا الصَّفِّ المُحَدَّدِ)
                    raw_record.is_valid = False # Mark raw record as invalid (عَلِّمِ السِّجِلَّ الخَامَ كَغَيْرِ صَالِحٍ)
                    raw_record.error_message = str(err) # Save exact reason why validation failed (احْفَظِ السَّبَبَ الدَّقِيقَ لِفَشَلِ التَّحَقُّقِ)
                    raw_record.save(update_fields=["is_valid", "error_message"]) # Save error status and message to database (احْفَظْ حَالَةَ الخَطَأِ وَرِسَالَتَهُ فِي قَاعِدَةِ البَيَانَاتِ)
                    invalid_count += 1 # Increment invalid row counter (زِدْ عَدَّادَ الصُّفُوفِ غَيْرِ الصَّالِحَةِ بِوَاحِدٍ)

        batch.total_rows = len(rows) # Store total rows processed in batch (احْفَظْ إِجْمَالِيَّ الصُّفُوفِ المُعَالَجَةِ فِي الدُّفْعَةِ)
        batch.valid_rows = valid_count # Store count of valid rows in batch (احْفَظْ عَدَدَ الصُّفُوفِ الصَّالِحَةِ فِي الدُّفْعَةِ)
        batch.invalid_rows = invalid_count # Store count of invalid rows in batch (احْفَظْ عَدَدَ الصُّفُوفِ غَيْرِ الصَّالِحَةِ فِي الدُّفْعَةِ)
        batch.status = IngestionBatch.Status.COMPLETED # Mark batch status as COMPLETED (عَلِّمْ حَالَةَ الدُّفْعَةِ كَـ COMPLETED)
        batch.completed_at = timezone.now() # Record completion timestamp (سَجِّلْ طَابِعَ وَقْتِ الِانْتِهَاءِ)
        batch.save() # Persist updated batch metrics to database (احْفَظْ مَقَايِيسَ الدُّفْعَةِ المُحَدَّثَةَ فِي قَاعِدَةِ البَيَانَاتِ)
    except Exception: # Catch any unexpected file-level error (الْتَقِطْ أَيَّ خَطَأٍ غَيْرِ مُتَوَقَّعٍ عَلَى مُسْتَوَى المَلَفِّ)
        batch.status = IngestionBatch.Status.FAILED # Mark batch status as FAILED (عَلِّمْ حَالَةَ الدُّفْعَةِ كَـ FAILED)
        batch.completed_at = timezone.now() # Record timestamp when batch failed (سَجِّلِ الطَّابِعَ الزَّمَنِيَّ لِفَشَلِ الدُّفْعَةِ)
        batch.save(update_fields=["status", "completed_at"]) # Save failure status to database (احْفَظْ حَالَةَ الفَشَلِ فِي قَاعِدَةِ البَيَانَاتِ)
        raise # Re-raise exception so caller sees full error traceback (أَعِدْ إِثَارَةَ الِاسْتِثْنَاءِ لِيَرَى المُسْتَدْعِي تَتَبُّعَ الخَطَأِ الكَامِلَ)

    return batch # Return completed IngestionBatch summary object (أَرْجِعْ كَائِنَ مُلَخَّصِ IngestionBatch المُكْتَمِلِ)

def get_category_analytics() -> dict[str, Any]:
    overall = CleanedRecord.objects.aggregate(
        total_records=Count("id"),
        avg_metric=Avg("metric_value"),
        min_metric=Min("metric_value"),
        max_metric=Max("metric_value"),
        sum_metric=Sum("metric_value"),
    )

    by_category = list(
        CleanedRecord.objects.values("category")
    )