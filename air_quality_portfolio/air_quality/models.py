# "from django.db import models" imports Django's toolbox for building database tables (يَسْتَوْرِدُ صُنْدُوقَ أَدَوَاتِ Django لِبِنَاءِ جَدَاوِلِ قَاعِدَةِ الْبَيَانَاتِ)
from django.db import models


# "class City(models.Model):" creates a database table named "City" by borrowing powers from Django's "models.Model" ("class City(models.Model):" يُنشِئُ جَدْوَلًا فِي قَاعِدَةِ الْبَيَانَاتِ بِاسْمِ "City" عَبْرَ اسْتِعَارَةِ الْقُدُرَاتِ مِنْ "models.Model" فِي Django)
class City(models.Model):
    # "CharField" means a short text column; "max_length=100" limits it to 100 letters ("CharField" يَعْنِي عَمُودَ نَصٍّ قَصِيرٍ؛ "max_length=100" يُحَدِّدُهُ بِـ 100 حَرْفٍ كَحَدٍّ أَقْصَى)
    name = models.CharField(max_length=100)

    # Another short text column for the country name (عَمُودُ نَصٍّ قَصِيرٍ آخَرُ لِاسْمِ الْبَلَدِ)
    country = models.CharField(max_length=100)

    # "FloatField" means a column for decimal numbers, like 50.2649 (Katowice's latitude) ("FloatField" يَعْنِي عَمُودًا لِلْأَرْقَامِ الْعَشْرِيَّةِ، مِثْلَ 50.2649 خَطِّ عَرْضِ مَدِينَةِ كَاتُوفِيتْسِي)
    latitude = models.FloatField()

    # Another decimal number column for longitude, like 19.0238 (عَمُودُ أَرْقَامٍ عَشْرِيَّةٍ آخَرُ لِخَطِّ الطُّولِ، مِثْلَ 19.0238)
    longitude = models.FloatField()

    # "def __str__(self):" tells Python how to print a City row as readable text instead of "City object (1)" ("def __str__(self):" تُخْبِرُ بَايْثُون كَيْفَ يَطْبَعُ صَفَّ الْمَدِينَةِ كَنَصٍّ مَقْرُوءٍ بَدَلًا مِنْ "City object (1)")
    def __str__(self):
        # "f\"{self.name}, {self.country}\"" glues the city name and country together, e.g., "Katowice, Poland" (تَلْصِقُ اسْمَ الْمَدِينَةِ وَالْبَلَدِ مَعًا، مِثْلَ "Katowice, Poland")
        return f"{self.name}, {self.country}"


# Creates a second database table named "AirQualityReading" to store pollution measurements over time (يُنشِئُ جَدْوَلًا ثَانِيًا فِي قَاعِدَةِ الْبَيَانَاتِ بِاسْمِ "AirQualityReading" لِتَخْزِينِ قِيَاسَاتِ التَّلَوُّثِ مَعَ مُرُورِ الزَّمَنِ)
class AirQualityReading(models.Model):
    # "ForeignKey(City, ...)" links this reading to a specific row in the City table (يَرْبُطُ هَذَا الْقِيَاسَ بِصَفٍّ مُعَيَّنٍ فِي جَدْوَلِ City)
    # "on_delete=models.CASCADE" means: if you delete a city, automatically delete its readings too (يَعْنِي: إِذَا حَذَفْتَ مَدِينَةً، فَاحْذِفْ جَمِيعَ قِيَاسَاتِهَا تِلْقَائِيًّا أَيْضًا)
    # "related_name='readings'" gives us a shortcut to grab all readings of a city via "city.readings.all()" (يَمْنَحُنَا اخْتِصَارًا لِجَلْبِ جَمِيعِ قِيَاسَاتِ مَدِينَةٍ مَا عَبْرَ "city.readings.all()")
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='readings')

    # "FloatField" stores the PM2.5 pollution value; "null=True, blank=True" allows leaving it empty if data is missing ("FloatField" يُخَزِّنُ قِيمَةَ تَلَوُّثِ PM2.5؛ "null=True, blank=True" يَسْمَحُ بِتَرْكِهِ فَارِغًا إِذَا كَانَتِ الْبَيَانَاتُ مَفْقُودَةً)
    pm25 = models.FloatField(null=True, blank=True)

    # "IntegerField" stores whole numbers (like 42 or 150) for the Air Quality Index (AQI) ("IntegerField" يُخَزِّنُ أَرْقَامًا صَحِيحَةً مِثْلَ 42 أَوْ 150 لِمُؤَشِّرِ جَوْدَةِ الْهَوَاءِ AQI)
    aqi = models.IntegerField(null=True, blank=True)

    # "DateTimeField" stores the exact date and time; "auto_now_add=True" stamps the current time automatically when a new row is created ("DateTimeField" يُخَزِّنُ التَّارِيخَ وَالْوَقْتَ بِدِقَّةٍ؛ "auto_now_add=True" يَطْبَعُ الْوَقْتَ الْحَالِيَّ تِلْقَائِيًّا عِنْدَ إِنْشَاءِ صَفٍّ جَدِيدٍ)
    recorded_at = models.DateTimeField(auto_now_add=True)

    # Controls how each reading row looks when printed (يَتَحَكَّمُ فِي شَكْلِ طِبَاعَةِ كُلِّ صَفِّ قِيَاسٍ)
    def __str__(self):
        # Shows the city name, the AQI number, and the timestamp together (يَعْرِضُ اسْمَ الْمَدِينَةِ وَرَقْمَ AQI وَالْوَقْتَ مَعًا)
        return f"{self.city.name} - AQI: {self.aqi} ({self.recorded_at})"
