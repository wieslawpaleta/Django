from django.urls import path # Import path function to map URL patterns to views (اسْتَوْرِدْ دَالَّةَ path لِرَبْطِ أَنْمَاطِ العَنَاوِينِ بِالعُرُوضِ)

from ingestion.views import analytics_summary_api # Import our analytics JSON view function (اسْتَوْرِدْ دَالَّةَ عَرْضِ JSON التَّحْلِيلِيِّ الخَاصَّةَ بِنَا)

urlpatterns = [ # List of URL routes belonging to the ingestion app (قَائِمَةُ مَسَارَاتِ العَنَاوِينِ التَّابِعَةِ لِتَطْبِيقِ ingestion)
    path("api/analytics/summary/", analytics_summary_api, name="analytics_summary_api"), # Map /api/analytics/summary/ to analytics_summary_api (ارْبِطْ /api/analytics/summary/ بِدَالَّةِ analytics_summary_api)
] # Close urlpatterns list (أَغْلِقْ قَائِمَةَ urlpatterns)