from django.shortcuts import render
from django.http import HttpRequest, JsonResponse # Import request type and JSON HTTP response class (اسْتَوْرِدْ نَوْعَ الطَّلَبِ وَفِئَةَ اسْتِجَابَةِ JSON لِـ HTTP)
from django.views.decorators.http import require_GET # Import decorator that allows only HTTP GET requests (اسْتَوْرِدِ المُزَخْرِفَ الَّذِي يَسْمَحُ بِطَلَبَاتِ HTTP GET فَقَطْ)

from ingestion.services import detect_zscore_anomalies, get_category_analytics # Import analytics aggregation helper function (اسْتَوْرِدْ دَالَّةَ التَّجْمِيعِ التَّحْلِيلِيِّ المُسَاعِدَةَ)


@require_GET # Allow only HTTP GET requests to this endpoint (اسْمَحْ بِطَلَبَاتِ HTTP GET فَقَطْ لِهَذِهِ النُّقْطَةِ)
def analytics_summary_api(request: HttpRequest) -> JsonResponse: # Define analytics JSON endpoint view (عَرِّفْ عَرْضَ نِقْطَةِ نِهَايَةِ JSON التَّحْلِيلِيَّةِ)
    category = request.GET.get("category") # Read optional category query parameter from URL (اقْرَأْ مُعَامِلَ اسْتِعْلَامِ category الِاخْتِيَارِيَّ مِنَ العُنْوَانِ)
    entity_id = request.GET.get("entity_id") # Read optional entity_id query parameter from URL (اقْرَأْ مُعَامِلَ اسْتِعْلَامِ entity_id الِاخْتِيَارِيَّ مِنَ العُنْوَانِ)
    raw_batch_id = request.GET.get("batch_id") # Read optional batch_id string from URL query params (اقْرَأْ نَصَّ batch_id الِاخْتِيَارِيَّ مِنْ مُعَامِلَاتِ اسْتِعْلَامِ العُنْوَانِ)

    batch_id: int | None = None # Default batch_id to None when not provided (اجْعَلِ القِيمَةَ الِافْتِرَاضِيَّةَ لِـ batch_id هِيَ None عِنْدَ عَدَمِ تَقْدِيمِهِ)
    if raw_batch_id is not None and raw_batch_id != "": # Check if batch_id parameter was supplied (تَحَقَّقْ مَا إِذَا تَمَّ تَوْفِيرُ مُعَامِلِ batch_id)
        try: # Try converting raw_batch_id to an integer (حَاوِلْ تَحْوِيلَ raw_batch_id إِلَى عَدَدٍ صَحِيحٍ)
            batch_id = int(raw_batch_id) # Parse string into integer ID (حَلِّلِ النَّصَّ إِلَى مُعَرِّفٍ رَقْمِيٍّ صَحِيحٍ)
        except ValueError: # Catch non-integer values like "abc" (الْتَقِطِ القِيَمَ غَيْرَ الرَّقْمِيَّةِ الصَّحِيحَةِ مِثْلَ "abc")
            return JsonResponse( # Return HTTP 400 JSON error response (أَرْجِعِ اسْتِجَابَةَ خَطَأِ JSON بِرَمْزِ HTTP 400)
                {"error": "Invalid batch_id query parameter; must be an integer."}, # Explain why the query param was rejected (اشْرَحْ لِمَاذَا تَمَّ رَفْضُ مُعَامِلِ الِاسْتِعْلَامِ)
                status=400, # Set HTTP status code to 400 Bad Request (عَيِّنْ رَمْزَ حَالَةِ HTTP إِلَى 400 لِلطَّلَبِ غَيْرِ الصَّالِحِ)
            ) # Close error JsonResponse call (أَغْلِقِ اسْتِدْعَاءَ JsonResponse لِلْخَطَأِ)

    data = get_category_analytics( # Call service layer with parsed query filters (اسْتَدْعِ طَبَقَةَ الخِدْمَةِ مَعَ مُرَشِّحَاتِ الِاسْتِعْلَامِ المُحَلَّلَةِ)
        category=category, # Pass optional category filter (مَرِّرْ مُرَشِّحَ category الِاخْتِيَارِيَّ)
        entity_id=entity_id, # Pass optional entity_id filter (مَرِّرْ مُرَشِّحَ entity_id الِاخْتِيَارِيَّ)
        batch_id=batch_id, # Pass optional integer batch_id filter (مَرِّرْ مُرَشِّحَ batch_id الرَّقْمِيَّ الِاخْتِيَارِيَّ)
    ) # Close get_category_analytics call (أَغْلِقِ اسْتِدْعَاءَ get_category_analytics)
    return JsonResponse(data) # Return filtered summary JSON with HTTP 200 (أَرْجِعْ مُلَخَّصَ JSON المُصَفَّى بِرَمْزِ HTTP 200)

@require_GET
def anomalies_api(request: HttpRequest) -> JsonResponse:
    raw_threshold = request.GET.get("threshold", "2.0")
    raw_batch_id = request.GET.get("batch_id")

    try:
        threshold = float(raw_threshold)
    except ValueError:
        return JsonResponse(
            {"error": "Invalid threshold query parameter; must be a number."},
            status=400,
        )

    if threshold <= 0:
        return JsonResponse(
            {"error": "threshold must be greater than 0."},
            status=400,
        )

    batch_id: int | None = None
    if raw_batch_id is not None and raw_batch_id != "":