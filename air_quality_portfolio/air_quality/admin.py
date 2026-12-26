# "from django.contrib import admin" imports Django's built-in admin dashboard toolbox (يَسْتَوْرِدُ صُنْدُوقَ أَدَوَاتِ لَوْحَةِ تَحَكُّمِ الْإِدَارَةِ الْمُدْمَجَةِ فِي Django)
from django.contrib import admin

# "from .models import City, AirQualityReading" grabs our two tables from the "models.py" file in this same folder (".") (يَجْلِبُ جَدْوَلَيْنَا مِنْ مِلَفِّ "models.py" فِي نَفْسِ هَذَا الْمُجَلَّدِ ("."))
from .models import City, AirQualityReading


# "@admin.register(City)" is a decorator (like a sticky note) telling Django: "Manage the City table using the settings in the class below" ("@admin.register(City)" هُوَ مُزَخْرِفٌ مِثْلَ مُلَاحَظَةٍ لَاصِقَةٍ يُخْبِرُ Django: "أَدِرْ جَدْوَلَ City بِاسْتِخْدَامِ الْإِعْدَادَاتِ فِي الصَّفِّ أَدْنَاهُ")
@admin.register(City)
# "class CityAdmin(admin.ModelAdmin):" creates a custom control panel for the City table (يُنشِئُ لَوْحَةَ تَحَكُّمٍ مُخَصَّصَةً لِجَدْوَلِ City)
class CityAdmin(admin.ModelAdmin):
    # "list_display" chooses which columns are shown in the admin table list (تَخْتَارُ الْأَعْمِدَةَ الَّتِي سَتُعْرَضُ فِي قَائِمَةِ جَدْوَلِ الْإِدَارَةِ)
    list_display = ('name', 'country', 'latitude', 'longitude')

    # "search_fields" adds a search bar at the top that searches inside the name and country columns (تُضِيفُ شَرِيطَ بَحْثٍ فِي الْأَعْلَى يَبْحَثُ دَاخِلَ عَمُودَيِ الْاسْمِ وَالْبَلَدِ)
    search_fields = ('name', 'country')


# Connects the AirQualityReading table to the custom settings class right below it (يَرْبُطُ جَدْوَلَ AirQualityReading بِصَفِّ الْإِعْدَادَاتِ الْمُخَصَّصِ أَدْنَاهُ مُبَاشَرَةً)
@admin.register(AirQualityReading)
# Creates a custom control panel for the AirQualityReading table (يُنشِئُ لَوْحَةَ تَحَكُّمٍ مُخَصَّصَةً لِجَدْوَلِ AirQualityReading)
class AirQualityReadingAdmin(admin.ModelAdmin):
    # Shows these 4 columns side by side for every pollution reading (تَعْرِضُ هَذِهِ الْأَعْمِدَةَ الْأَرْبَعَةَ جَنْبًا إِلَى جَنْبٍ لِكُلِّ قِيَاسِ تَلَوُّثٍ)
    list_display = ('city', 'pm25', 'aqi', 'recorded_at')

    # "list_filter" adds a filter sidebar on the right so you can filter readings by city or date (تُضِيفُ شَرِيطَ تَصْفِيَةٍ جَانِبِيًّا عَلَى الْيَمِينِ حَتَّى تَتَمَكَّنَ مِنْ تَصْفِيَةِ الْقِيَاسَاتِ حَسَبَ الْمَدِينَةِ أَوِ التَّارِيخِ)
    list_filter = ('city', 'recorded_at')
