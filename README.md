# 321 Code

**321 Code 1.2** to lokalne środowisko AI dla Windows i CMD. Łączy chat, agenta projektowego, edytor, bibliotekę modeli GGUF, diagnostykę oraz uniwersalne integracje MCP w jednym terminalowym interfejsie.

## Najważniejsze obszary

| Moduł | Funkcja |
|---|---|
| Chat | Rozmowa z lokalnym modelem lub zgodnym API, historia i załączniki. |
| Agent | Analiza folderu projektu i przygotowywanie zmian do zatwierdzenia. |
| Code | Otwieranie, edycja i zapisywanie plików projektu. |
| Projects | Przeglądanie folderów i wykrywanie technologii. |
| Models | Biblioteka lokalnych modeli GGUF. |
| **MCP** | Podłączanie serwerów Model Context Protocol i udostępnianie ich narzędzi AI. |
| API | Konfiguracja usług zgodnych z OpenAI Chat Completions. |
| Terminal | Ograniczone komendy diagnostyczne. |
| Settings / History | Ustawienia i lokalna historia rozmów. |

## MCP — uniwersalne integracje

MCP nie jest ograniczone do Roblox Studio. Możesz podłączać dowolne zgodne serwery MCP, np. integracje do edytorów, repozytoriów, lokalnych plików, aplikacji kreatywnych lub własnych usług.

Obsługiwane transporty:
- **STDIO** — uruchamianie lokalnego serwera jako procesu.
- **Streamable HTTP** — połączenie z serwerem przez HTTPS lub localhost.

### Konfiguracja

1. Najpierw podłącz model w konfiguratorze 321 Code.
2. Otwórz zakładkę **MCP**.
3. Wpisz nazwę integracji.
4. Wybierz STDIO lub HTTP.
5. Dla STDIO wpisz komendę i argumenty jako tablicę JSON, np. `["-y","nazwa-pakietu"]`. Dla HTTP wpisz adres serwera.
6. Zatwierdź uruchomienie/połączenie z serwerem.
7. Kliknij odświeżanie narzędzi, aby zobaczyć katalog.

Po podłączeniu 321 Code przekazuje modelowi nazwy narzędzi i ich schematy. Gdy model poprosi o użycie narzędzia, aplikacja pokaże serwer, nazwę narzędzia i argumenty. **Wywołanie nie nastąpi bez potwierdzenia użytkownika.**

MCP może wykonywać działania w zewnętrznych aplikacjach. Podłączaj wyłącznie serwery, których pochodzenie i działanie znasz. Lokalny serwer STDIO uruchamia wskazany program na Twoim komputerze.

## Instalacja

1. Pobierz repozytorium i rozpakuj je.
2. Zainstaluj Python 3.10 lub nowszy.
3. Uruchom `install.bat`.
4. Otwórz nowe okno CMD i wpisz:

```cmd
321 CODE
```

Instalator korzysta z prywatnego środowiska Pythona w katalogu użytkownika. Nie wymaga globalnej instalacji bibliotek.

### Polecenia

- `321 CODE` — uruchom aplikację.
- `321 --version` — pokaż wersję.
- `321 --doctor` — diagnostyka komputera.
- `321 --reset-setup` — ponowna konfiguracja modelu.

## Modele

Możesz podłączyć lokalny plik GGUF, model z Hugging Face albo zewnętrzne API zgodne z OpenAI Chat Completions. Lokalny runtime llama.cpp w tej wersji jest przygotowany dla Windows x64 CPU.

## Bezpieczeństwo i prywatność

- Agent nie zapisuje zmian bez potwierdzenia.
- Propozycje agenta są sprawdzane pod kątem niebezpiecznych ścieżek i plików sekretów.
- Wykonanie narzędzia MCP wymaga osobnego potwierdzenia.
- Uruchomienie lokalnego serwera MCP również wymaga potwierdzenia.
- Nie podłączaj nieznanych serwerów MCP: ich narzędzia mogą zmieniać pliki lub działać w innych aplikacjach.
- Przy lokalnym GGUF rozmowy pozostają na komputerze. Zewnętrzne API otrzymuje wysyłane do niego zapytania.
- Klucze API są przechowywane lokalnie; nie umieszczaj ich w repozytorium.

## Testy

```cmd
python -m pip install -e .
python -m py_compile main.py
python -m unittest discover -s tests -v
```

## Znane ograniczenia

- Chat wykonuje maksymalnie jedno wywołanie MCP na jedną wiadomość użytkownika; kolejne działania można zlecić w następnym kroku.
- Dostępne narzędzia i ich możliwości zależą od podłączonego serwera MCP.
- Nie każdy model potrafi poprawnie generować wywołania narzędzi. Model musi stosować się do formatu żądania MCP opisanego przez 321 Code.
- Lokalny runtime llama.cpp nie dobiera jeszcze automatycznie backendu CUDA.
