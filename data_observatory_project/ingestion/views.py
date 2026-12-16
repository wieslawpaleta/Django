from django.shortcuts import render
from django.http import HttpRequest, JsonResponse # Import request type and JSON HTTP response class (اسْتَوْرِدْ نَوْعَ الطَّلَبِ وَفِئَةَ اسْتِجَابَةِ JSON لِـ HTTP)
from django.views.decorators.http import require_GET # Import decorator that allows only HTTP GET requests (اسْتَوْرِدِ المُزَخْرِفَ الَّذِي يَسْمَحُ بِطَلَبَاتِ HTTP GET فَقَطْ)

from ingestion.services import get_category_analytics # Import analytics aggregation helper function (اسْتَوْرِدْ دَالَّةَ التَّجْمِيعِ التَّحْلِيلِيِّ المُسَاعِدَةَ)


@require_GET # Reject non-GET methods like POST or DELETE with HTTP 405 (ارْفُضِ الطَّلَبَاتِ غَيْرَ GET مِثْلَ POST أَوْ DELETE بِرَمْزِ HTTP 405)
def analytics_summary_api(request: HttpRequest) -> JsonResponse: # Define view returning JSON summary metrics (عَرِّفْ عَرْضًا يُرْجِعُ المَقَايِيسَ المُلَخَّصَةَ بِصِيغَةِ JSON)
    category = request.GET.get("category")
    entity_id = request.GET.get("entity_id")
    raw_batch_id = request.GET.get("batch_id")

    batch_id: int | None = None 
    if raw_batch_id is not None and raw_batch_id != "":
        try:
            batch_id = int(raw_batch_id)
        except ValueError:
            return JsonResponse(
                {"error": ""}
            )
    
    data = get_category_analytics() # Compute overall and per-category analytics from CleanedRecord (احْسُبِ التَّحْلِيلَاتِ العَامَّةَ وَلِكُلِّ فِئَةٍ مِنْ CleanedRecord)
    return JsonResponse(data) # Serialize dictionary to JSON response with status 200 (حَوِّلِ القَامُوسَ إِلَى اسْتِجَابَةِ JSON بِحَالَةِ 200)