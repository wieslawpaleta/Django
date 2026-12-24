from django.urls import path # Import path for URL routing (اسْتَوْرِدْ path لِتَوْجِيهِ العَنَاوِينِ)

from ingestion.views import analytics_summary_api, anomalies_api, dashboard_view # Import dashboard and API views (اسْتَوْرِدْ عَرْضَ لَوْحَةِ المَعْلُومَاتِ وَالوَاجِهَاتِ البَرْمَجِيَّةِ)

urlpatterns = [ # App URL patterns (أَنْمَاطُ عَنَاوِينِ التَّطْبِيقِ)
    path("", dashboard_view, name="dashboard"), # Map home URL / to dashboard_view (ارْبِطِ الرَّابِطَ الرَّئِيسِيَّ / بِعَرْضِ dashboard_view)
    path("api/analytics/summary/", analytics_summary_api, name="analytics_summary_api"), # Summary JSON API (وَاجِهَةُ JSON لِلْمُلَخَّصِ)
    path("api/analytics/anomalies/", anomalies_api, name="anomalies_api"), # Anomalies JSON API (وَاجِهَةُ JSON لِلشُّذُوذِ)
] # Close urlpatterns (أَغْلِقْ urlpatterns)