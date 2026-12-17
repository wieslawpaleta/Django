import json
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import TestCase
from django.urls import reverse

from ingestion.models import CleanedRecord, IngestionBatch, RawRecord
from ingestion.services import run_ingestion_pipeline, validate_and_clean_row

class ValidationTests(TestCase):
    def test_valid_row_is_cleaned_and_normalized(self) -> None:
        

# Create your tests here.
