# Data Ingestion & Analytics Observatory (Django) # Repository title for your portfolio (عُنْوَانُ المُسْتَوْدَعِ لِمِلَفِّ أَعْمَالِكَ)

A Django-based data ingestion, validation, analytics, and statistical anomaly-detection service built for Data Engineering and Data Science workflows. # Short summary of what the project does (مُلَخَّصٌ قَصِيرٌ لِمَا يَفْعَلُهُ المَشْرُوعُ)

## Architecture # Section heading explaining layers (عُنْوَانُ القِسْمِ لِشَرْحِ الطَّبَقَاتِ)

- **Ingestion & Validation (`ingestion/services.py`, `ingestion/management/commands/ingest_data.py`)**: Reads CSV/JSON batches, preserves immutable raw payloads, isolates bad rows with error messages, and writes cleaned records inside an atomic transaction. # Bullet describing ingestion layer (نُقْطَةٌ تَصِفُ طَبَقَةَ الإِدْخَالِ)
- **Admin Observability (`ingestion/admin.py`)**: Exposes batches, raw JSON rows, validation errors, and cleaned records for manual auditing. # Bullet describing admin layer (نُقْطَةٌ تَصِفُ طَبَقَةَ الإِدَارَةِ)
- **Analytics & Anomaly APIs (`ingestion/views.py`, `ingestion/urls.py`)**: Serves ORM aggregations with query filters and z-score feature summaries/outliers. # Bullet describing API layer (نُقْطَةٌ تَصِفُ طَبَقَةَ الوَاجِهَاتِ البَرْمَجِيَّةِ)

## Database Schema # Section heading for ORM models (عُنْوَانُ القِسْمِ لِنَمَاذِجِ قَاعِدَةِ البَيَانَاتِ)

| Model | Purpose | Key Fields | # Markdown table header (رَأْسُ جَدْوَلِ مَارْكْدَاوْن) |
| --- | --- | --- | # Table separator row (صَفُّ فَاصِلِ الجَدْوَلِ) |
| `IngestionBatch` | Tracks pipeline runs and counts | `source_name`, `status`, `total_rows`, `valid_rows`, `invalid_rows` | # Batch table row (صَفُّ جَدْوَلِ الدُّفْعَاتِ) |
| `RawRecord` | Stores unmodified incoming JSON rows | `batch`, `row_number`, `payload`, `is_valid`, `error_message` | # Raw record table row (صَفُّ جَدْوَلِ السِّجِلَّاتِ الخَامِ) |
| `CleanedRecord` | Stores typed records for SQL/ML | `batch`, `raw_record`, `entity_id`, `metric_value`, `category`, `recorded_at` | # Cleaned record table row (صَفُّ جَدْوَلِ السِّجِلَّاتِ المُنَظَّفَةِ) |

## Quickstart # Section heading for setup commands (عُنْوَانُ القِسْمِ لِأَوَامِرِ التَّشْغِيلِ السَّرِيعِ)

```bash
python -m venv .venv # Create virtual environment (أَنْشِئْ بِئَةً افْتِرَاضِيَّةً)
source .venv/bin/activate # Activate virtual environment on macOS/Linux (فَعِّلِ البِيئَةَ الِافْتِرَاضِيَّةَ)
pip install django # Install Django (ثَبِّتْ دِجَانْغُو)
python manage.py migrate # Apply database migrations (طَبِّقْ تَرْحِيلَاتِ قَاعِدَةِ البَيَانَاتِ)
python manage.py ingest_data data/sample_metrics.csv # Ingest sample CSV batch (أَدْخِلْ دُفْعَةَ CSV التَّجْرِيبِيَّةَ)
python manage.py runserver # Start development server (شَغِّلْ خَادِمَ التَّطْوِيرِ)
``` # Close quickstart code block (أَغْلِقْ كُتْلَةَ شِيفْرَةِ التَّشْغِيلِ السَّرِيعِ)

## Endpoints # Section heading for HTTP routes (عُنْوَانُ القِسْمِ لِمَسَارَاتِ HTTP)

- `GET /api/analytics/summary/?category=&entity_id=&batch_id=` — Overall and per-category aggregations (`Count`, `Avg`, `Min`, `Max`, `Sum`) with `400` validation on invalid `batch_id`. # Summary endpoint docs (تَوْثِيقُ نِقْطَةِ المُلَخَّصِ)
- `GET /api/analytics/anomalies/?threshold=2.0&batch_id=` — Per-category feature summaries (`mean`, `std_dev`, `min`, `max`, `count`) and z-score flagged outliers. # Anomaly endpoint docs (تَوْثِيقُ نِقْطَةِ الشُّذُوذِ)

## Testing # Section heading for unit tests (عُنْوَانُ القِسْمِ لِوَحَدَاتِ الِاخْتِبَارِ)

```bash
python manage.py test # Run Django unit test suite (شَغِّلْ مَجْمُوعَةَ اخْتِبَارَاتِ دِجَانْغُو)
``` # Close testing code block (أَغْلِقْ كُتْلَةَ شِيفْرَةِ الِاخْتِبَارِ)
