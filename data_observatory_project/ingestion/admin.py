from django.contrib import admin # Import Django admin module to register models in the admin UI (اسْتَوْرِدْ وَحْدَةَ إِدَارَةِ دِجَانْغُو لِتَسْجِيلِ النَّمَاذِجِ فِي وَاجِهَةِ الإِدَارَةِ)

from ingestion.models import CleanedRecord, IngestionBatch, RawRecord # Import our three database models (اسْتَوْرِدْ نَمَاذِجَ قَاعِدَةِ البَيَانَاتِ الثَّلَاثَةَ الخَاصَّةَ بِنَا)


@admin.register(IngestionBatch) # Register IngestionBatch model in Django Admin (سَجِّلْ نَمُوذَجَ IngestionBatch فِي لَوْحَةِ إِدَارَةِ دِجَانْغُو)
class IngestionBatchAdmin(admin.ModelAdmin): # Customize how IngestionBatch appears in Django Admin (خَصِّصْ كَيْفِيَّةَ ظُهُورِ IngestionBatch فِي لَوْحَةِ إِدَارَةِ دِجَانْغُو)
    list_display = ( # Columns shown in the IngestionBatch list table (الأَعْمِدَةُ الظَّاهِرَةُ فِي جَدْوَلِ قَائِمَةِ IngestionBatch)
        "id", # Show batch primary key ID (اعْرِضْ مُعَرِّفَ الدُّفْعَةِ الأَسَاسِيَّ)
        "source_name", # Show source filename or stream name (اعْرِضِ اسْمَ المَلَفِّ المَصْدَرِيِّ أَوِ المَجْرَى)
        "status", # Show pending/completed/failed status (اعْرِضِ الحَالَةَ: قَيْدَ الِانْتِظَارِ أَوْ مُكْتَمِلَةً أَوْ فَاشِلَةً)
        "total_rows", # Show total incoming rows (اعْرِضْ إِجْمَالِيَّ الصُّفُوفِ الوَارِدَةِ)
        "valid_rows", # Show count of valid rows (اعْرِضْ عَدَدَ الصُّفُوفِ الصَّالِحَةِ)
        "invalid_rows", # Show count of invalid rows (اعْرِضْ عَدَدَ الصُّفُوفِ غَيْرِ الصَّالِحَةِ)
        "created_at", # Show when batch was created (اعْرِضْ وَقْتَ إِنْشَاءِ الدُّفْعَةِ)
    ) # Close list_display tuple (أَغْلِقْ صَفَّ list_display)
    list_filter = ("status", "created_at") # Add right-sidebar filters by status and creation date (أَضِفْ مُرَشِّحَاتٍ جَانِبِيَّةً حَسَبَ الحَالَةِ وَتَارِيخِ الإِنْشَاءِ)


@admin.register(RawRecord) # Register RawRecord model in Django Admin (سَجِّلْ نَمُوذَجَ RawRecord فِي لَوْحَةِ إِدَارَةِ دِجَانْغُو)
class RawRecordAdmin(admin.ModelAdmin): # Customize how RawRecord appears in Django Admin (خَصِّصْ كَيْفِيَّةَ ظُهُورِ RawRecord فِي لَوْحَةِ إِدَارَةِ دِجَانْغُو)
    list_display = ("id", "batch", "row_number", "is_valid", "error_message", "ingested_at") # Show validation status and error message in list view (اعْرِضْ حَالَةَ التَّحَقُّقِ وَرِسَالَةَ الخَطَأِ فِي عَرْضِ القَائِمَةِ)
    list_filter = ("is_valid", "batch") # Filter raw rows by valid/invalid flag or batch (صَفِّ الصُّفُوفَ الخَامَ حَسَبَ الصَّلَاحِيَةِ أَوِ الدُّفْعَةِ)
    search_fields = ("error_message",) # Enable search box over error messages (فَعِّلْ صُنْدُوقَ البَحْثِ فِي رَسَائِلِ الخَطَأِ)


@admin.register(CleanedRecord) # Register CleanedRecord model in Django Admin (سَجِّلْ نَمُوذَجَ CleanedRecord فِي لَوْحَةِ إِدَارَةِ دِجَانْغُو)
class CleanedRecordAdmin(admin.ModelAdmin): # Customize how CleanedRecord appears in Django Admin (خَصِّصْ كَيْفِيَّةَ ظُهُورِ CleanedRecord فِي لَوْحَةِ إِدَارَةِ دِجَانْغُو)
    list_display = ("id", "entity_id", "category", "metric_value", "recorded_at", "batch") # Show cleaned analytical fields in list view (اعْرِضِ الحُقُولَ التَّحْلِيلِيَّةَ المُنَظَّفَةَ فِي عَرْضِ القَائِمَةِ)
    list_filter = ("category", "batch") # Filter cleaned records by category or batch (صَفِّ السِّجِلَّاتِ المُنَظَّفَةَ حَسَبَ الفِئَةِ أَوِ الدُّفْعَةِ)
    search_fields = ("entity_id",) # Search cleaned records by entity_id (ابْحَثْ فِي السِّجِلَّاتِ المُنَظَّفَةِ بِحَسَبِ entity_id)