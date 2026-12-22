from django.urls import path # Import path for URL routing (اسْتَوْرِدْ path لِتَوْجِيهِ العَنَاوِينِ)

from ingestion.views import analytics_summary_api, anomalies_api # Import summary and anomaly views (اسْتَوْرِدْ عَرْضَيِ المُلَخَّصِ وَالشُّذُوذِ)

urlpatterns = [ # App URL patterns (أَنْمَاطُ عَنَاوِينِ التَّطْبِيقِ)
    path("api/analytics/summary/", analytics_summary_api, name="analytics_summary_api"), # Summary endpoint (نِقْطَةُ نِهَايَةِ المُلَخَّصِ)
    path("api/analytics/anomalies/", anomalies_api, name="anomalies_api"), # Anomaly detection endpoint (نِقْطَةُ نِهَايَةِ اكْتِشَافِ الشُّذُوذِ)
] # Close urlpatterns (أَغْلِقْ urlpatterns)
