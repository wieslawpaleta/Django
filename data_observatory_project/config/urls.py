"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin # Import Django admin site object (اسْتَوْرِدْ كَائِنَ مَوْقِعِ إِدَارَةِ دِجَانْغُو)
from django.urls import include, path # Import include to attach app URL files and path for routes (اسْتَوْرِدْ include لِإِلْحَاقِ مَلَفَّاتِ عَنَاوِينِ التَّطْبِيقَاتِ وَpath لِلْمَسَارَاتِ)

urlpatterns = [ # Root URL configuration list for the project (قَائِمَةُ تَكْوِينِ العَنَاوِينِ الجِذْرِيَّةِ لِلْمَشْرُوعِ)
    path("admin/", admin.site.urls), # Keep built-in Django admin URLs under /admin/ (أَبْقِ عَنَاوِينَ إِدَارَةِ دِجَانْغُو المُدْمَجَةَ تَحْتَ /admin/)
    path("", include("ingestion.urls")), # Include all routes defined in ingestion/urls.py (أَدْرِجْ جَمِيعَ المَسَارَاتِ المُعَرَّفَةِ فِي ingestion/urls.py)
] # Close root urlpatterns list (أَغْلِقْ قَائِمَةَ urlpatterns الجِذْرِيَّةَ)