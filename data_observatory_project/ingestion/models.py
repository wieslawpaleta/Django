from django.db import models # Import Django ORM model classes and field types (اسْتَوْرِدْ فِئَاتِ نَمَاذِجِ دِجَانْغُو وَأَنْوَاعَ الحُقُولِ)


class IngestionBatch(models.Model): # Define table representing one data batch or pipeline run (عَرِّفْ جَدْوَلًا يُمَثِّلُ دُفْعَةَ بَيَانَاتٍ وَاحِدَةً أَوْ تَشْغِيلًا لِخَطِّ المُعَالَجَةِ)
    class Status(models.TextChoices): # Define allowed status values cleanly (عَرِّفْ قِيَمَ الحَالَةِ المَسْمُوحِ بِهَا بِشَكْلٍ وَاضِحٍ)
        PENDING = "pending", "Pending" # Batch is waiting to be processed (الدُّفْعَةُ تَنْتَظِرُ المُعَالَجَةَ)
        COMPLETED = "completed", "Completed" # Batch finished processing successfully (أَنْهَتِ الدُّفْعَةُ المُعَالَجَةَ بِنَجَاحٍ)
        FAILED = "failed", "Failed" # Batch encountered a fatal error (وَاجَهَتِ الدُّفْعَةُ خَطَأً جَسِيمًا)

    source_name = models.CharField(max_length=255) # Store name of file, API, or data source (احْفَظِ اسْمَ المَلَفِّ أَوِ الوَاجِهَةِ البَرْمَجِيَّةِ أَوْ مَصْدَرِ البَيَانَاتِ)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING) # Track current batch status (تَتَبَّعْ حَالَةَ الدُّفْعَةِ الحَالِيَّةَ)
    total_rows = models.PositiveIntegerField(default=0) # Store total incoming rows in this batch (احْفَظْ إِجْمَالِيَّ الصُّفُوفِ الوَارِدَةِ فِي هَذِهِ الدُّفْعَةِ)
    valid_rows = models.PositiveIntegerField(default=0) # Store count of rows that passed validation (احْفَظْ عَدَدَ الصُّفُوفِ الَّتِي اجْتَازَتِ التَّحَقُّقَ)
    invalid_rows = models.PositiveIntegerField(default=0) # Store count of rows that failed validation (احْفَظْ عَدَدَ الصُّفُوفِ الَّتِي فَشِلَتْ فِي التَّحَقُّقِ)
    created_at = models.DateTimeField(auto_now_add=True) # Automatically record timestamp when batch is created (سَجِّلِ الطَّابِعَ الزَّمَنِيَّ تِلْقَائِيًّا عِنْدَ إِنْشَاءِ الدُّفْعَةِ)
    completed_at = models.DateTimeField(null=True, blank=True) # Optional timestamp set when batch finishes (طَابِعٌ زَمَنِيٌّ اخْتِيَارِيٌّ يُحَدَّدُ عِنْدَ انْتِهَاءِ الدُّفْعَةِ)

    def __str__(self) -> str: # Define human-readable label for admin and debugging (عَرِّفْ تَسْمِيَةً مَقْرُوءَةً لِلْإِدَارَةِ وَتَتَبُّعِ الأَخْطَاءِ)
        return f"{self.source_name} ({self.status})" # Return source name and status together (أَرْجِعِ اسْمَ المَصْدَرِ وَالحَالَةَ مَعًا)


class RawRecord(models.Model): # Define table storing raw incoming records as JSON (عَرِّفْ جَدْوَلًا يَحْفَظُ السِّجِلَّاتِ الخَامَ الوَارِدَةَ بِصِيغَةِ JSON)
    batch = models.ForeignKey(IngestionBatch, on_delete=models.CASCADE, related_name="raw_records") # Link each raw record to its parent batch (ارْبِطْ كُلَّ سِجِلٍّ خَامٍ بِدُفْعَتِهِ الأَسَاسِيَّةِ)
    row_number = models.PositiveIntegerField() # Store original row position inside the source batch (احْفَظْ تَرْتِيبَ الصَّفِّ الأَصْلِيَّ دَاخِلَ الدُّفْعَةِ المَصْدَرِيَّةِ)
    payload = models.JSONField() # Store unmodified raw key-value data as JSON (احْفَظِ البَيَانَاتِ الخَامَ غَيْرَ المُعَدَّلَةِ بِصِيغَةِ JSON)
    is_valid = models.BooleanField(default=False) # Flag whether validation checks passed for this row (عَلِّمْ مَا إِذَا كَانَتْ فُحُوصُ التَّحَقُّقِ قَدْ نَجَحَتْ لِهَذَا الصَّفِّ)
    error_message = models.TextField(blank=True) # Store validation error details if row is invalid (احْفَظْ تَفَاصِيلَ خَطَأِ التَّحَقُّقِ إِذَا كَانَ الصَّفُّ غَيْرَ صَالِحٍ)
    ingested_at = models.DateTimeField(auto_now_add=True) # Automatically record when raw row was saved (سَجِّلْ تِلْقَائِيًّا وَقْتَ حِفْظِ الصَّفِّ الخَامِ)

    class Meta: # Define table-level metadata options (عَرِّفْ خِيَارَاتِ البَيَانَاتِ الوَصْفِيَّةِ عَلَى مُسْتَوَى الجَدْوَلِ)
        ordering = ["batch", "row_number"] # Order raw records by batch and row number by default (رَتِّبِ السِّجِلَّاتِ الخَامَ حَسَبَ الدُّفْعَةِ وَرَقْمِ الصَّفِّ افْتِرَاضِيًّا)


class CleanedRecord(models.Model): # Define table storing cleaned, typed records for analytics/ML (عَرِّفْ جَدْوَلًا يَحْفَظُ السِّجِلَّاتِ المُنَظَّفَةَ لِلتَّحْلِيلِ أَوِ التَّعَلُّمِ الآلِيِّ)
    batch = models.ForeignKey(IngestionBatch, on_delete=models.CASCADE, related_name="cleaned_records") # Link cleaned record to its ingestion batch (ارْبِطِ السِّجِلَّ المُنَظَّفَ بِدُفْعَةِ الإِدْخَالِ الخَاصَّةِ بِهِ)
    raw_record = models.OneToOneField(RawRecord, on_delete=models.CASCADE, related_name="cleaned_record") # Link one-to-one with the source RawRecord (ارْبِطْ بِعَلَاقَةِ وَاحِدٍ لِوَاحِدٍ مَعَ السِّجِلِّ الخَامِ المَصْدَرِيِّ)
    entity_id = models.CharField(max_length=100, db_index=True) # Store indexed entity/sensor/user identifier for fast lookup (احْفَظْ مُعَرِّفَ الكِيَانِ أَوِ المُسْتَشْعَرِ مُفَهْرَسًا لِلْبَحْثِ السَّرِيعِ)
    metric_value = models.FloatField() # Store cleaned numeric measurement for analysis or modeling (احْفَظِ القِيمَةَ الرَّقْمِيَّةَ المُنَظَّفَةَ لِلتَّحْلِيلِ أَوِ النَّمَذَجَةِ)
    category = models.CharField(max_length=100, db_index=True) # Store normalized category label for grouping/filtering (احْفَظْ تَسْمِيَةَ الفِئَةِ المُوَحَّدَةِ لِلتَّجْمِيعِ أَوِ التَّصْفِيَةِ)
    recorded_at = models.DateTimeField() # Store parsed timestamp when the event or observation occurred (احْفَظِ الطَّابِعَ الزَّمَنِيَّ المُحَلَّلَ لِوُقُوعِ الحَدَثِ أَوِ الرَّصْدِ)
    cleaned_at = models.DateTimeField(auto_now_add=True) # Automatically record when cleaned record was created (سَجِّلْ تِلْقَائِيًّا وَقْتَ إِنْشَاءِ السِّجِلِّ المُنَظَّفِ)

    class Meta: # Define table-level metadata options (عَرِّفْ خِيَارَاتِ البَيَانَاتِ الوَصْفِيَّةِ عَلَى مُسْتَوَى الجَدْوَلِ)
        ordering = ["-recorded_at"] # Show newest recorded observations first by default (اعْرِضْ أَحْدَثَ الرَّصْدِيَّاتِ المُسَجَّلَةِ أَوَّلًا افْتِرَاضِيًّا)