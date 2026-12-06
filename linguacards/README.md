
![App Screenshot](screenshots/home.png)

<!-- Main project title using a single # for Heading 1 (Główny tytuł projektu z pojedynczym znakiem # oznaczającym Nagłówek 1) -->
# LinguaCards — Foreign Language Flashcard App

<!-- Short introductory summary describing the purpose of the project (Krótkie podsumowanie wstępne opisujące cel projektu) -->
A clean, full-stack **Django** web application built to help language learners organize vocabulary, track learning progress, and practice flashcards in an interactive Study Mode.

---

<!-- Section heading using ## for Heading 2 (Nagłówek sekcji z podwójnym znakiem ## oznaczającym Nagłówek 2) -->
## Key Features

<!-- Bullet list using - to highlight implemented functionality (Lista wypunktowana ze znakiem - podkreślająca zaimplementowane funkcje) -->
- **Full CRUD Vocabulary Management:** Create, view, edit, and delete flashcards with foreign words, translations, language tags, and learned status.
- **Interactive Study Mode:** Practice vocabulary with random flashcards, on-demand translation reveal, and filtering by language or unlearned words.
- **Search & Multi-Criteria Filtering:** Filter flashcards by keyword (foreign word or translation), language, and learned/not-learned status.
- **Dynamic Sorting:** Sort vocabulary lists by newest first, oldest first, or alphabetically (A–Z).
- **Live Learning Progress Tracker:** Displays a real-time counter (`Learned X / Total Y`) and visual progress bar across all saved words.
- **Django Admin Integration:** Manage vocabulary records directly through Django's built-in admin interface.

---

## Tech Stack

- **Backend:** Python 3, Django
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Django Templates)
- **Database:** SQLite3 (Django ORM)

---

## Project Structure

<!-- Code block using triple backticks to render a clean directory tree (Blok kodu z potrójnym znakiem backtick do wyświetlenia czystego drzewa katalogów) -->
```text
linguacards/
├── linguacards/               # Main Django project configuration (Główna konfiguracja projektu Django)
│   ├── settings.py            # Project settings and installed apps (Ustawienia projektu i zarejestrowane aplikacje)
│   └── urls.py                # Root URL routing (Główny routing adresów URL)
├── vocabulary/                # Core flashcard application (Główna aplikacja fiszek)
│   ├── models.py              # Word database model (Model bazy danych Word)
│   ├── forms.py               # ModelForm for creating and editing words (ModelForm do tworzenia i edycji słówek)
│   ├── views.py               # Views for list, CRUD, filtering, and study mode (Widoki listy, CRUD, filtrowania i trybu nauki)
│   ├── urls.py                # App-level URL patterns (Wzorce adresów URL aplikacji)
│   ├── admin.py               # Admin panel model registration (Rejestracja modelu w panelu admina)
│   ├── static/vocabulary/     # Custom CSS stylesheets (Własne arkusze stylów CSS)
│   └── templates/vocabulary/  # HTML templates (Szablony HTML)
├── manage.py                  # Django CLI management utility (Narzędzie wiersza poleceń Django)
└── README.md                  # Project documentation (Dokumentacja projektu)