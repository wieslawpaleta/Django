from pathlib import Path # Import Path to resolve and check the input file path (اسْتَوْرِدْ Path لِتَحْدِيدِ مَسَارِ مَلَفِّ الإِدْخَالِ وَالتَّحَقُّقِ مِنْهُ)

from django.core.management.base import BaseCommand, CommandError # Import Django base CLI command class and error helper (اسْتَوْرِدْ فِئَةَ أَمْرِ سَطْرِ الأَوَامِرِ الأَسَاسِيَّةَ فِي دِجَانْغُو وَمُسَاعِدَ الأَخْطَاءِ)

from ingestion.services import run_ingestion_pipeline # Import our ingestion service function (اسْتَوْرِدْ دَالَّةَ خِدْمَةِ الإِدْخَالِ الخَاصَّةَ بِنَا)


class Command(BaseCommand): # Define custom management command class named Command (عَرِّفْ فِئَةَ أَمْرِ إِدَارَةٍ مُخَصَّصَةٍ بِاسْمِ Command)
    help = "Ingest and validate a CSV or JSON data file into the observatory." # Describe what this command does in --help output (صِفْ مَا يَفْعَلُهُ هَذَا الأَمْرُ فِي مُخْرَجَاتِ --help)

    def add_arguments(self, parser) -> None: # Define CLI arguments accepted by this command (عَرِّفْ مُعَامِلَاتِ سَطْرِ الأَوَامِرِ الَّتِي يَقْبَلُهَا هَذَا الأَمْرُ)
        parser.add_argument("file_path", type=str, help="Path to CSV or JSON file") # Require one positional file_path argument from terminal (اطْلُبْ مُعَامِلَ file_path إِجْبَارِيًّا مِنَ الطَّرَفِيَّةِ)

    def handle(self, *args, **options) -> None: # Define main execution method called when command runs (عَرِّفْ دَالَّةَ التَّنْفِيذِ الرَّئِيسِيَّةَ الَّتِي تُسْتَدْعَى عِنْدَ تَشْغِيلِ الأَمْرِ)
        file_path = Path(options["file_path"]).resolve() # Convert input path string into an absolute Path object (حَوِّلْ نَصَّ مَسَارِ الإِدْخَالِ إِلَى كَائِنِ Path مُطْلَقٍ)
        if not file_path.exists(): # Check whether the file actually exists on disk (تَحَقَّقْ مَا إِذَا كَانَ المَلَفُّ مَوْجُودًا بِالفِعْلِ عَلَى القُرْصِ)
            raise CommandError(f"File not found: {file_path}") # Stop command cleanly and print error if file is missing (أَوْقِفِ الأَمْرَ بِشَكْلٍ نَظِيفٍ وَاطْبَعْ خَطَأً إِذَا كَانَ المَلَفُّ مَفْقُودًا)

        batch = run_ingestion_pipeline(file_path) # Run ingestion pipeline and store returned IngestionBatch (شَغِّلْ خَطَّ الإِدْخَالِ وَاحْفَظْ كَائِنَ IngestionBatch المُعَادَ)
        self.stdout.write( # Print formatted summary message to terminal (اطْبَعْ رِسَالَةَ مُلَخَّصٍ مُنَسَّقَةً فِي الطَّرَفِيَّةِ)
            self.style.SUCCESS( # Style output text in green to show success (نَسِّقْ نَصَّ المُخْرَجَاتِ بِاللَّوْنِ الأَخْضَرِ لِإِظْهَارِ النَّجَاحِ)
                f"Batch #{batch.id} ({batch.source_name}): " # Include batch ID and source filename (ضَمِّنْ مُعَرِّفَ الدُّفْعَةِ وَاسْمَ المَلَفِّ المَصْدَرِيِّ)
                f"total={batch.total_rows}, valid={batch.valid_rows}, invalid={batch.invalid_rows}" # Show total, valid, and invalid row counts (اعْرِضْ إِجْمَالِيَّ الصُّفُوفِ وَالصَّالِحَةَ وَغَيْرَ الصَّالِحَةِ)
            ) # Close SUCCESS styling wrapper (أَغْلِقْ غِلَافَ تَنْسِيقِ SUCCESS)
        ) # Close stdout.write call (أَغْلِقْ اسْتِدْعَاءَ stdout.write)