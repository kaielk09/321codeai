# 321 Code

**321 Code 1.3** to lokalne środowisko AI dla Windows i CMD. Łączy chat, agenta projektowego, edytor, bibliotekę modeli GGUF, diagnostykę oraz uniwersalne integracje MCP w jednym terminalowym interfejsie.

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

## Roblox Studio MCP

Zakładka **Roblox MCP** jest dedykowana połączeniu 321 Code z serwerem MCP dla Roblox Studio. Nie zmienia to przeznaczenia całego programu: 321 Code pozostaje uniwersalnym asystentem do programowania i pracy z różnymi projektami.

1. Skopiuj konfigurację JSON udostępnioną przez wybrany serwer Roblox MCP.
2. Otwórz zakładkę **Roblox MCP**.
3. Wklej cały JSON do pola konfiguracji.
4. Kliknij **Połącz z Roblox Studio**.
5. U góry zobaczysz status połączenia, a poniżej listę narzędzi serwera.

Obsługiwane są typowe wpisy `mcpServers` zawierające `command` i `args` (opcjonalnie `env`) albo adres `url`. Konfiguracja musi wskazywać jeden serwer Roblox. Połączenie jest sprawdzane przez pobranie listy narzędzi. Przed uruchomieniem lokalnego procesu 321 Code prosi o potwierdzenie.

Narzędzia Roblox MCP są udostępniane modelowi w czacie. Każde wywołanie narzędzia wymaga osobnego zatwierdzenia. Działanie zależy od możliwości serwera MCP oraz modelu, który musi poprawnie rozpoznawać żądania narzędzi.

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

- Chat wykonuje maksymalnie jedno wywołanie MCP na jedną wiadomość użytkownika; kolejne działania można zlecić w następnym kroku. Zakładka MCP w tej wersji służy konkretnie do połączenia z Roblox Studio, a nie do zarządzania wieloma różnymi serwerami.
- Dostępne narzędzia i ich możliwości zależą od podłączonego serwera MCP.
- Nie każdy model potrafi poprawnie generować wywołania narzędzi. Model musi stosować się do formatu żądania MCP opisanego przez 321 Code.
- Lokalny runtime llama.cpp nie dobiera jeszcze automatycznie backendu CUDA.
