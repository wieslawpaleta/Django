import random # Imports Python's built-in random module so we can pick random flashcards (Importuje wbudowany moduł random z Pythona, aby móc losować fiszki)
from django.db.models import Q 
from django.shortcuts import render, redirect, get_object_or_404  # Imports get_object_or_404 to fetch a database item or return an HTTP 404 error if it does not exist (Importuje get_object_or_404 do pobrania elementu bazy danych lub zwrócenia błędu HTTP 404, jeśli nie istnieje)
from .models import Word  # Imports our Word model (Importuje nasz model Word)
from .forms import WordForm  # Imports our WordForm class (Importuje naszą klasę WordForm)

def word_list(view_request):  # Defines the word list view function (Definiuje funkcję widoku listy słówek)
    search_query = view_request.GET.get('search', '').strip()  # Gets 'search' text from URL query string and strips outer spaces (Pobiera tekst 'search' z parametrów URL i usuwa zewnętrzne spacje)
    selected_language = view_request.GET.get('language', '').strip()  # Gets 'language' filter value from URL query string (Pobiera wartość filtra 'language' z parametrów URL)
    selected_status = view_request.GET.get('status', '').strip()  # Gets 'status' filter value ('learned', 'not_learned', or '') from URL (Pobiera wartość filtra 'status' — 'learned', 'not_learned' lub '' — z URL)
    selected_sort = view_request.GET.get('sort', 'newest').strip()  # Gets 'sort' option from URL, defaulting to 'newest' if not specified (Pobiera opcję 'sort' z URL, domyślnie ustawiając 'newest', jeśli nie podano)

    words_queryset = Word.objects.all()  # Starts with all Word records from the database (Zaczyna od wszystkich rekordów Word z bazy danych)

    if search_query:  # Filters by search text if provided (Filtruje po wyszukiwanym tekście, jeśli został podany)
        words_queryset = words_queryset.filter(  # Applies search filter to queryset (Stosuje filtr wyszukiwania do zapytania)
            Q(foreign_word__icontains=search_query) | Q(translation__icontains=search_query)  # Matches case-insensitively in foreign_word OR translation (Pasuje bez względu na wielkość liter w foreign_word LUB translation)
        )  # Closes search filter (Zamyka filtr wyszukiwania)

    if selected_language:  # Filters by language if a specific language was chosen (Filtruje po języku, jeśli wybrano konkretny język)
        words_queryset = words_queryset.filter(language__iexact=selected_language)  # Matches language name ignoring letter case (Dopasowuje nazwę języka bez względu na wielkość liter)

    if selected_status == 'learned':  # Filters for learned words only (Filtruje tylko słówka nauczone)
        words_queryset = words_queryset.filter(is_learned=True)  # Keeps only flashcards where is_learned is True (Zostawia tylko fiszki, gdzie is_learned ma wartość True)
    elif selected_status == 'not_learned':  # Filters for not-yet-learned words (Filtruje słówka jeszcze nienauczone)
        words_queryset = words_queryset.filter(is_learned=False)  # Keeps only flashcards where is_learned is False (Zostawia tylko fiszki, gdzie is_learned ma wartość False)

    if selected_sort == 'oldest':  # Checks if user chose oldest-first sorting (Sprawdza, czy użytkownik wybrał sortowanie od najstarszych)
        words_queryset = words_queryset.order_by('created_at')  # Orders records ascending by creation date, oldest first (Sortuje rekordy rosnąco po dacie utworzenia, najstarsze jako pierwsze)
    elif selected_sort == 'az':  # Checks if user chose alphabetical A-Z sorting (Sprawdza, czy użytkownik wybrał sortowanie alfabetyczne A-Z)
        words_queryset = words_queryset.order_by('foreign_word')  # Orders records alphabetically by foreign_word (Sortuje rekordy alfabetycznie po polu foreign_word)
    else:  # Default case when selected_sort is 'newest' or any unknown value (Domyślny przypadek, gdy selected_sort to 'newest' lub dowolna inna wartość)
        selected_sort = 'newest'  # Normalizes variable to 'newest' so the template dropdown matches (Normalizuje zmienną do 'newest', aby lista rozwijana w szablonie pasowała)
        words_queryset = words_queryset.order_by('-created_at')  # Orders records descending by creation date using minus sign, newest first (Sortuje rekordy malejąco po dacie utworzenia za pomocą znaku minus, najnowsze jako pierwsze)

    total_count = Word.objects.count()  # Counts total number of flashcards in the entire Word table (Liczy łączną liczbę fiszek w całej tabeli Word)
    learned_count = Word.objects.filter(is_learned=True).count()  # Counts how many flashcards are marked as learned (Liczy, ile fiszek jest oznaczonych jako nauczone)
    progress_percent = round((learned_count / total_count) * 100) if total_count > 0 else 0  # Calculates rounded completion percentage, avoiding division by zero (Oblicza zaokrąglony procent ukończenia, unikając dzielenia przez zero)

    available_languages = (  # Prepares sorted unique languages from existing words (Przygotowuje posortowane unikalne języki z istniejących słówek)
        Word.objects.order_by('language')  # Sorts alphabetically by language (Sortuje alfabetycznie po języku)
        .values_list('language', flat=True)  # Extracts language strings as a flat list (Wyciąga nazwy języków jako płaską listę)
        .distinct()  # Removes duplicates (Usuwa duplikaty)
    )  # Closes language query (Zamyka zapytanie o języki)

    context_dictionary = {  # Packs data for rendering the template (Pakuje dane do wyrenderowania szablonu)
        'words': words_queryset,  # Filtered and sorted flashcards to display (Przefiltrowane i posortowane fiszki do wyświetlenia)
        'languages': available_languages,  # Unique languages for dropdown (Unikalne języki do listy rozwijanej)
        'search_query': search_query,  # Preserves search input value (Zachowuje wartość pola wyszukiwania)
        'selected_language': selected_language,  # Preserves selected language option (Zachowuje wybraną opcję języka)
        'selected_status': selected_status,  # Preserves selected learned/not_learned status option (Zachowuje wybraną opcję statusu nauczone/nienauczone)
        'selected_sort': selected_sort,  # Preserves active sorting option for the dropdown (Zachowuje aktywną opcję sortowania dla listy rozwijanej)
        'total_count': total_count,  # Total number of flashcards in the app (Łączna liczba fiszek w aplikacji)
        'learned_count': learned_count,  # Number of flashcards marked as learned (Liczba fiszek oznaczonych jako nauczone)
        'progress_percent': progress_percent,  # Percentage of learned flashcards (0-100) (Procent nauczonych fiszek w zakresie 0-100)
    }  # Closes context dictionary (Zamyka słownik kontekstu)

    return render(view_request, 'vocabulary/word_list.html', context_dictionary)  # Renders word_list.html with context (Renderuje word_list.html z kontekstem)
def add_word(view_request):  # Defines the add word view function (Definiuje funkcję widoku dodawania słówka)
    if view_request.method == 'POST':  # Checks if form was submitted (Sprawdza, czy formularz został przesłany)
        form = WordForm(view_request.POST)  # Creates form with posted data (Tworzy formularz z przesłanymi danymi)
        if form.is_valid():  # Checks if data is valid (Sprawdza, czy dane są poprawne)
            form.save()  # Saves new word to database (Zapisuje nowe słowo do bazy danych)
            return redirect('word_list')  # Redirects to list page (Przekierowuje do strony listy)
    else:
        form = WordForm()  # Creates empty form (Tworzy pusty formularz)
    
    context_dictionary = {'form': form}  # Packs form into context (Pakuje formularz do kontekstu)
    return render(view_request, 'vocabulary/word_form.html', context_dictionary)  # Renders form template (Renderuje szablon formularza)

def update_word(view_request, word_pk):  # Defines a view function to edit a word, taking its unique ID (pk) as an argument (Definiuje funkcję widoku do edycji słówka, przyjmując jego unikalne ID (pk) jako argument)
    word_item = get_object_or_404(Word, pk=word_pk)  # Fetches the specific word by primary key or shows 404 error page if missing (Pobiera konkretne słowo po kluczu głównym lub pokazuje stronę błędu 404, jeśli go brakuje)
    if view_request.method == 'POST':  # Checks if the user submitted updated data (Sprawdza, czy użytkownik przesłał zaktualizowane dane)
        form = WordForm(view_request.POST, instance=word_item)  # Creates form with submitted data attached to the existing word instance (Tworzy formularz z przesłanymi danymi przypisanymi do istniejącej instancji słówka)
        if form.is_valid():  # Checks if the updated data is valid (Sprawdza, czy zaktualizowane dane są poprawne)
            form.save()  # Overwrites and saves changes to the database record (Nadpisuje i zapisuje zmiany w rekordu bazy danych)
            return redirect('word_list')  # Redirects back to the main word list page (Przekierowuje z powrotem do głównej strony listy słówek)
    else:
        form = WordForm(instance=word_item)  # Creates form pre-filled with the existing word's data for editing (Tworzy formularz wstępnie wypełniony danymi istniejącego słówka do edycji)
    
    context_dictionary = {'form': form, 'word': word_item}  # Packs form and word item into context dictionary (Pakuje formularz i element słówka do słownika kontekstu)
    return render(view_request, 'vocabulary/word_form.html', context_dictionary)  # Renders the shared form template (Renderuje współdzielony szablon formularza)

def delete_word(view_request, word_pk):  # Defines a view function to delete a word using its primary key (Definiuje funkcję widoku do usuwania słówka za pomocą jego klucza głównego)
    word_item = get_object_or_404(Word, pk=word_pk)  # Fetches the word or returns 404 error (Pobiera słówko lub zwraca błąd 404)
    if view_request.method == 'POST':  # Checks if the user confirmed deletion by submitting the confirmation form (Sprawdza, czy użytkownik potwierdził usunięcie, wysyłając formularz potwierdzenia)
        word_item.delete()  # Deletes this specific record from the database table (Usuwa ten konkretny rekord z tabeli bazy danych)
        return redirect('word_list')  # Redirects back to the word list page (Przekierowuje z powrotem do strony listy słówek)
    
    context_dictionary = {'word': word_item}  # Packs word item into context for confirmation display (Pakuje element słówka do kontekstu w celu wyświetlenia potwierdzenia)
    return render(view_request, 'vocabulary/word_confirm_delete.html', context_dictionary)  # Renders the delete confirmation HTML template (Renderuje szablon HTML potwierdzenia usunięcia)

def study_mode(view_request):  # Defines the study_mode view function with filtering options (Definiuje funkcję widoku study_mode z opcjami filtrowania)
    selected_language = view_request.GET.get('language', '').strip()  # Gets optional language filter from GET query string (Pobiera opcjonalny filtr języka z parametrów zapytania GET)
    only_unlearned = view_request.GET.get('only_unlearned') == 'on'  # Converts 'on' checkbox value into a boolean True/False (Zamienia wartość 'on' z pola wyboru na wartość logiczną True/False)

    study_queryset = Word.objects.all()  # Starts with all Word records in the database (Zaczyna od wszystkich rekordów Word w bazie danych)

    if selected_language:  # Filters by language if a specific language was chosen (Filtruje po języku, jeśli wybrano konkretny język)
        study_queryset = study_queryset.filter(language__iexact=selected_language)  # Keeps only words matching the selected language ignoring case (Zostawia tylko słówka pasujące do wybranego języka bez względu na wielkość liter)

    if only_unlearned:  # Filters for not-yet-learned words if checkbox is checked (Filtruje słówka jeszcze nienauczone, jeśli pole wyboru jest zaznaczone)
        study_queryset = study_queryset.filter(is_learned=False)  # Keeps only flashcards where is_learned is False (Zostawia tylko fiszki, gdzie is_learned ma wartość False)

    words_list = list(study_queryset)  # Converts filtered QuerySet to a Python list for random selection (Konwertuje przefiltrowany QuerySet na listę Pythona do losowania)
    random_word = random.choice(words_list) if words_list else None  # Picks one random word from matching cards, or None if pool is empty (Losuje jedno słowo z pasujących kart lub ustawia None, gdy pula jest pusta)

    available_languages = (  # Prepares sorted unique languages from all words in the database (Przygotowuje posortowane unikalne języki ze wszystkich słówek w bazie danych)
        Word.objects.order_by('language')  # Sorts alphabetically by language (Sortuje alfabetycznie po języku)
        .values_list('language', flat=True)  # Extracts language names as a flat list (Wyciąga nazwy języków jako płaską listę)
        .distinct()  # Removes duplicate language names (Usuwa powtarzające się nazwy języków)
    )  # Closes language query (Zamyka zapytanie o języki)

    context_dictionary = {  # Packs data for rendering study_mode.html (Pakuje dane do wyrenderowania study_mode.html)
        'word': random_word,  # Randomly chosen flashcard to practice (Losowo wybrana fiszka do ćwiczenia)
        'languages': available_languages,  # Unique languages for the filter dropdown (Unikalne języki do listy rozwijanej filtra)
        'selected_language': selected_language,  # Keeps selected language active across reloads (Utrzymuje wybrany język aktywny przy przeładowaniach)
        'only_unlearned': only_unlearned,  # Keeps 'Not Learned only' checkbox state across reloads (Utrzymuje stan pola wyboru 'Tylko nienauczone' przy przeładowaniach)
        'pool_count': len(words_list),  # Total number of flashcards available in the current study pool (Łączna liczba fiszek dostępnych w bieżącej puli nauki)
    }  # Closes context dictionary (Zamyka słownik kontekstu)

    return render(view_request, 'vocabulary/study_mode.html', context_dictionary)  # Renders study_mode.html with context (Renderuje study_mode.html z kontekstem)
    
def toggle_learned(view_request, word_pk):  # Defines view function to flip the is_learned status of a single word (Definiuje funkcję widoku do przełączania statusu is_learned pojedynczego słówka)
    word_item = get_object_or_404(Word, pk=word_pk)  # Fetches the word by primary key or returns a 404 page if not found (Pobiera słowo po kluczu głównym lub zwraca stronę 404, jeśli nie znaleziono)
    if view_request.method == 'POST':  # Ensures status changes are sent via POST request for safety (Zapewnia, że zmiany statusu są wysyłane przez żądanie POST dla bezpieczeństwa)
        word_item.is_learned = not word_item.is_learned  # Flips boolean value: True becomes False and False becomes True (Odwraca wartość logiczną: True staje się False, a False staje się True)
        word_item.save()  # Saves the updated is_learned value to the database (Zapisuje zaktualizowaną wartość is_learned w bazie danych)
    return redirect('word_list')  # Redirects user back to the main word list page (Przekierowuje użytkownika z powrotem na główną stronę listy słówek)