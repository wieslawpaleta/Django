from django.shortcuts import render
from django.http import HttpRequest, HttpResponse, JsonResponse # Import request type and JSON HTTP response class (اسْتَوْرِدْ نَوْعَ الطَّلَبِ وَفِئَةَ اسْتِجَابَةِ JSON لِـ HTTP)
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

@require_GET # Allow only HTTP GET requests to the anomalies endpoint (اسْمَحْ بِطَلَبَاتِ HTTP GET فَقَطْ لِنِقْطَةِ نِهَايَةِ الشُّذُوذِ)
def anomalies_api(request: HttpRequest) -> JsonResponse: # Define JSON endpoint returning feature summary and z-score anomalies (عَرِّفْ نِقْطَةَ نِهَايَةِ JSON تُرْجِعُ مُلَخَّصَ الخَصَائِصِ وَشُذُوذِ Z-Score)
    raw_threshold = request.GET.get("threshold", "2.0") # Read optional threshold query param, defaulting to 2.0 (اقْرَأْ مُعَامِلَ threshold الِاخْتِيَارِيَّ بِقِيمَةٍ افْتِرَاضِيَّةٍ 2.0)
    raw_batch_id = request.GET.get("batch_id") # Read optional batch_id query param (اقْرَأْ مُعَامِلَ batch_id الِاخْتِيَارِيَّ)

    try: # Parse threshold as a positive finite float (حَلِّلْ threshold كَعَدَدٍ عَشْرِيٍّ مُوجَبٍ مَحْدُودٍ)
        threshold = float(raw_threshold) # Convert threshold string to float (حَوِّلْ نَصَّ threshold إِلَى رَقْمٍ عَشْرِيٍّ)
    except ValueError: # Reject non-numeric threshold values (ارْفُضْ قِيَمَ threshold غَيْرَ الرَّقْمِيَّةِ)
        return JsonResponse( # Return HTTP 400 JSON error (أَرْجِعْ خَطَأَ JSON بِرَمْزِ HTTP 400)
            {"error": "Invalid threshold query parameter; must be a number."}, # Explain validation failure (اشْرَحْ سَبَبَ فَشَلِ التَّحَقُّقِ)
            status=400, # Set HTTP status to 400 Bad Request (عَيِّنْ حَالَةَ HTTP إِلَى 400)
        ) # Close error response (أَغْلِقِ اسْتِجَابَةَ الخَطَأِ)

    if threshold <= 0: # Ensure threshold is strictly positive (تَأَكَّدْ أَنَّ threshold مُوجَبٌ تَمَامًا)
        return JsonResponse( # Return HTTP 400 for non-positive threshold (أَرْجِعْ HTTP 400 لِعَتَبَةٍ غَيْرِ مُوجَبَةٍ)
            {"error": "threshold must be greater than 0."}, # Explain constraint (اشْرَحِ القَيْدَ)
            status=400, # Set HTTP status to 400 (عَيِّنْ حَالَةَ HTTP إِلَى 400)
        ) # Close error response (أَغْلِقِ اسْتِجَابَةَ الخَطَأِ)

    batch_id: int | None = None # Default batch_id to None when omitted (اجْعَلِ القِيمَةَ الِافْتِرَاضِيَّةَ لِـ batch_id هِيَ None عِنْدَ حَذْفِهِ)
    if raw_batch_id is not None and raw_batch_id != "": # Check if batch_id was provided (تَحَقَّقْ مَا إِذَا تَمَّ تَقْدِيمُ batch_id)
        try: # Parse batch_id as integer (حَلِّلْ batch_id كَعَدَدٍ صَحِيحٍ)
            batch_id = int(raw_batch_id) # Convert batch_id string to int (حَوِّلْ نَصَّ batch_id إِلَى عَدَدٍ صَحِيحٍ)
        except ValueError: # Reject non-integer batch_id (ارْفُضْ batch_id غَيْرَ الرَّقْمِيِّ الصَّحِيحِ)
            return JsonResponse( # Return HTTP 400 JSON error (أَرْجِعْ خَطَأَ JSON بِرَمْزِ HTTP 400)
                {"error": "Invalid batch_id query parameter; must be an integer."}, # Explain validation failure (اشْرَحْ سَبَبَ فَشَلِ التَّحَقُّقِ)
                status=400, # Set HTTP status to 400 (عَيِّنْ حَالَةَ HTTP إِلَى 400)
            ) # Close error response (أَغْلِقِ اسْتِجَابَةَ الخَطَأِ)

    payload = detect_zscore_anomalies(threshold=threshold, batch_id=batch_id) # Compute feature summaries and anomalies (احْسُبْ مُلَخَّصَ الخَصَائِصِ وَحَالَاتِ الشُّذُوذِ)
    return JsonResponse(payload) # Return JSON response with HTTP 200 (أَرْجِعِ اسْتِجَابَةَ JSON بِرَمْزِ HTTP 200)

@require_GET
def dashboard_view(request: HttpResponse) -> HttpResponse:
    summary = get_category_analytics()
    anomaly_data = detect_zscore_anomalies(threshold=1.5)

    overall = summary["overall"]
    rows_html = ""
    for item in summary["by_category"]: