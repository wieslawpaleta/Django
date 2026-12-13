from django.contrib import admin

from ingestion.models import CleanedRecord, IngestionBatch, RawRecord

# Register your models here.

@admin.register(IngestionBatch)
class IngestionBatchAdmin(admin.ModelAdmin):
