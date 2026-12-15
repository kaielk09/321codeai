# 321 Code

**321 Code** to uniwersalne środowisko programistyczne AI dla programistów, uczniów, hobbystów i zespołów. Interfejs pozostaje w całości w terminalu Windows CMD (TUI) — nie zamieniamy go na osobną aplikację okienkową. Czarno-fioletowy workspace ma służyć do pracy z różnymi językami, frameworkami i repozytoriami, a nie tylko z jednym projektem lub komputerem. Każdy użytkownik wybiera własny model, folder projektu i ustawienia.

## Instalacja

1. Pobierz repozytorium jako ZIP i rozpakuj je albo sklonuj przez Git.
2. Zainstaluj Python 3.10 lub nowszy.
3. Uruchom `install.bat`.

Instalator tworzy prywatne środowisko Pythona w `%LOCALAPPDATA%\321Code\runtime`, instaluje zależności aplikacji i dodaje komendę uruchamiającą do PATH użytkownika. Nie instaluje pakietów globalnie. Ustawienia, historia i dane aplikacji są przechowywane w `%LOCALAPPDATA%\321Code\data`.

Po instalacji zamknij i ponownie otwórz CMD. Uruchom:

```cmd
321 CODE
```

Dostępne polecenia:

- `321 --version` — wyświetla wersję.
- `321 --doctor` — sprawdza podstawowe informacje o instalacji.
- `321 --reset-setup` — ponownie otwiera konfigurację źródła AI.

## Pierwsze uruchomienie

W konfiguratorze możesz wybrać jedno ze źródeł:

1. **Plik GGUF z komputera** — wskaż istniejący model.
2. **Hugging Face** — wklej link do repozytorium lub pliku GGUF. Jeśli repozytorium zawiera kilka modeli, podaj dokładną nazwę pliku.
3. **API (opcjonalnie)** — połączenie z usługą zgodną z formatem OpenAI Chat Completions.

Przy lokalnym GGUF aplikacja automatycznie pobiera i uruchamia oficjalny silnik llama.cpp dla Windows x64 CPU. Nie trzeba instalować ani obsługiwać Ollama. Model i rozmowy pozostają na komputerze; zapytania nie są wysyłane do usługi AI w chmurze. Internet jest potrzebny do pobrania silnika lub modelu z Hugging Face. Zewnętrzne API jest używane wyłącznie po świadomym skonfigurowaniu takiego połączenia.

Silnik lokalny może uruchamiać się do 180 sekund, a test generowania odpowiedzi ma limit 90 sekund. Test połączenia API ma limit 15 sekund. Duże modele GGUF mogą wymagać więcej pamięci RAM lub VRAM, niż ma dostępny komputer.

## Funkcje

- **Czat** — rozmowa z modelem, załączanie plików i folderów oraz lokalna historia do 80 ostatnich wiadomości.
- **Agent** — analizuje wybrany projekt, przygotowuje propozycję zmian i pokazuje listę plików przed zapisem. Zmiany wymagają zatwierdzenia.
- **Edytor kodu** — otwieranie i zapisywanie plików w wybranym folderze projektu.
- **Projekty** — przeglądanie struktury folderów i plików oraz automatyczne rozpoznawanie języków na podstawie rozszerzeń plików.
- **Wykrywanie środowiska** — diagnostyka systemu, architektury, procesora, RAM, karty graficznej i dostępnych narzędzi programistycznych.
- **Biblioteka modeli** — lista zaimportowanych modeli GGUF.
- **Połączenie API** — konfiguracja i test zgodnego endpointu.
- **Terminal** — ograniczona lista komend diagnostycznych, bez dowolnego wykonywania poleceń powłoki.
- **Ustawienia** — limity pracy agenta i zatwierdzanie zmian.
- **Historia** — lokalny podgląd zapisanej rozmowy.

Foldery są skanowane rekurencyjnie z limitami liczby plików i rozmiaru kontekstu. Pomijane są katalogi takie jak `.git`, `.venv`, `node_modules`, `build` i `dist`. Pliki binarne nie są automatycznie dekodowane, a archiwa ZIP nie są automatycznie rozpakowywane.

## Bezpieczeństwo

- Agent może proponować wyłącznie względne ścieżki wewnątrz wybranego projektu.
- Pliki środowiskowe, katalogi systemowe projektu i dowiązania symboliczne są blokowane.
- Istniejące pliki są kopiowane do `.321code-backups` przed nadpisaniem.
- Edytor zapisuje wyłącznie wewnątrz wybranego folderu projektu.
- Zapis edytora odbywa się przez plik tymczasowy i atomową podmianę.
- Wygenerowany kod nie jest uruchamiany automatycznie.
- Klucze API są przechowywane lokalnie w folderze danych użytkownika. Nie umieszczaj ich w repozytorium.

## Odinstalowanie

Uruchom w folderze projektu:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File uninstall.ps1
```

Skrypt usuwa prywatne środowisko aplikacji i aliasy komend. Nie usuwa folderów projektów ani modeli zapisanych poza prywatnym katalogiem aplikacji.

## Uniwersalność

Skaner projektu rozpoznaje m.in. Python, Lua, JavaScript, TypeScript, Java, Kotlin, Scala, C, C++, C#, F#, Rust, Go, Ruby, PHP, Swift, Dart, R, Julia, Elixir, Erlang, Haskell, Perl, Shell, PowerShell, HTML, CSS, SCSS, Vue, Svelte, Astro, SQL, Terraform, GraphQL i pliki konfiguracyjne. Lista jest oparta o typy plików, więc można pracować także z repozytoriami zawierającymi wiele języków jednocześnie.

Polecenie `321 --doctor` pokazuje profil komputera oraz wykryte narzędzia (np. Python, Node.js, Java, .NET, Go, Rust, GCC, Lua i Git). Wykrywanie służy diagnostyce — nie oznacza, że każdy kompilator jest instalowany automatycznie.

Interfejs i instalator pozostają obecnie przeznaczone dla Windows i CMD. Obsługa Linux/macOS nie jest jeszcze gotowa.

## Aktualne ograniczenia

To nadal rozwijana wersja MVP. Agent obsługuje propozycje pełnej zawartości plików JSON, ale nie ma jeszcze wizualnego podglądu różnic linia po linii ani zaawansowanego systemu patchy. Wbudowany silnik llama.cpp korzysta obecnie z pakietu Windows x64 CPU — wykrywanie GPU jest dostępne w diagnostyce, ale automatyczny dobór wersji CUDA/GPU pozostaje do wdrożenia. API obsługuje endpointy zgodne z OpenAI Chat Completions.
