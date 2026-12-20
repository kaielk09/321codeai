# 321 Code

**321 Code AI** to środowisko programistyczne AI dla Windows CMD i Android Termux. Obie platformy uruchamiają pełny interfejs Textual; na Termuxie układ dopasowuje się do ekranu telefonu i obsługuje klawiaturę ekranową. 🚀

## Windows CMD

1. Zainstaluj Python 3.10 lub nowszy.
2. Pobierz repozytorium i rozpakuj je.
3. Uruchom install.bat.
4. Zamknij i ponownie otwórz CMD.

Po instalacji z dowolnego folderu:

~~~cmd
321 code
~~~

Aby odinstalować:

~~~cmd
321 uninstall
~~~

Instalator tworzy prywatne środowisko Pythona, instaluje klienta MCP dla Roblox Studio i dodaje komendę do PATH użytkownika. Nie uruchamia aplikacji automatycznie.

## Android Termux

Otwórz Termux i wpisz:

~~~bash
pkg update -y
pkg install -y git
git clone --depth 1 https://github.com/kaielk09/321codeai.git
cd 321codeai
bash install-termux.sh
~~~

Instalator doinstaluje Pythona, pip oraz bibliotekę Textual w prywatnym środowisku `.venv`, skopiuje pełną aplikację (w tym `main.py`) i utworzy komendę `321`. Po instalacji **automatycznie uruchomi pełne GUI Textual** w terminalu Termux. Następnym razem wpisz `321 CODE`.

Po instalacji z dowolnego katalogu:

~~~bash
321 code
~~~

Odinstalowanie:

~~~bash
321 uninstall
~~~

Instalator kopiuje aplikację do `~/.local/share/321code`, tworzy prywatne środowisko Pythona z Textual i dodaje komendę `321` do `$PREFIX/bin`. Nie instaluje pakietu MCP w Termux, ponieważ jego zależność `pydantic-core` wymaga kompilacji Rust, która nie jest obecnie obsługiwana w standardowym środowisku instalatora Android. Połączenie Roblox Studio MCP jest przeznaczone dla Windows, gdzie Studio działa lokalnie.

## Polecenia

| Polecenie | Działanie |
|---|---|
| 321 code | Uruchamia 321 Code. |
| 321 uninstall | Usuwa instalację, komendę i prywatne dane aplikacji. |
| 321 --version | Pokazuje wersję. |
| 321 --doctor | Diagnostyka systemu. |
| 321 --reset-setup | Ponownie otwiera konfigurator modelu. |

## Funkcje

- 💬 Czat z wybranym modelem AI.
- 🧠 Agent analizujący projekt i proponujący zmiany do zatwierdzenia.
- 🧩 Edytor kodu.
- 📁 Przeglądanie plików projektu.
- 🖥️ Terminal i diagnostyka środowiska.
- 🎮 Opcjonalna integracja z wbudowanym Roblox Studio MCP — odczyt i edycja projektu, narzędzia Studio; każda operacja wymaga zatwierdzenia.
- 📱 Mobilny układ Termux: menu rozwijane, pełna szerokość czatu i wielowierszowe pole wiadomości.

## Połączenia API

W konfiguratorze wybierz protokół API i podaj Base URL, nazwę modelu oraz klucz (jeśli dostawca go wymaga):

- `openai-compatible` — OpenAI oraz usługi zgodne z Chat Completions, np. OpenRouter, Groq, Together, DeepSeek, Mistral, Fireworks, vLLM i wiele bramek lokalnych.
- `anthropic` — Anthropic Messages API.
- `gemini` — Google Gemini API.
- `ollama` — natywne API Ollama (`/api/chat`).

Dla innego dostawcy sprawdź, czy oferuje protokół OpenAI-compatible. Jeśli używa własnego formatu, potrzebny będzie osobny adapter.

## Modele i ograniczenia

- **Windows:** lokalny plik GGUF może być uruchamiany przez llama.cpp CPU. Automatyczny dobór CUDA/GPU nie jest jeszcze dostępny.
- **Termux:** uruchamia pełny interfejs Textual w układzie mobilnym. Czat używa wielowierszowego pola tekstowego i przycisku wysyłania. Lokalny silnik GGUF nie jest obecnie obsługiwany w tej wersji.
- **Roblox Studio MCP:** opcjonalne, działa na Windows na tym samym komputerze co Roblox Studio. Na Androidzie/Termux nie połączy się z lokalnym Studio.
- Klucz API jest wymagany tylko wtedy, gdy wybrana usługa API go wymaga. Lokalny model na Windows nie potrzebuje klucza API.
- W Termux może być potrzebne polecenie termux-setup-storage, aby uzyskać dostęp do plików telefonu.

## Bezpieczeństwo

Agent przygotowuje propozycje zmian i wymaga zatwierdzenia. Nie uruchamia wygenerowanego kodu automatycznie. Integracja Roblox Studio używa oficjalnego, wbudowanego serwera Studio przez lokalne stdio. Aby ją włączyć, najpierw w Roblox Studio wybierz Assistant → … → Manage MCP Servers → Enable Studio as MCP server. Następnie w 321 Code otwórz zakładkę Roblox Studio i kliknij Połącz. Jeśli biblioteka klienta MCP nie jest zainstalowana, wykonaj w CMD:
~~~cmd
%LOCALAPPDATA%\\321Code\\runtime\\Scripts\\python.exe -m pip install "mcp>=1.2,<2"
~~~
MCP jest dodatkiem: zwykły czat, edytor i agent działają bez niego. Po połączeniu model może zaproponować wywołanie narzędzia Roblox; każda operacja wymaga osobnego zatwierdzenia. Automatyczne wywoływanie narzędzi MCP obsługują obecnie połączenia OpenAI-compatible z funkcją tool calling. Nie wysyłaj poleceń, których skutków nie rozumiesz.


## Katalog dostawców API

Konfigurator API zawiera lokalny, przeszukiwalny katalog z 750 wpisami dostawców oraz 10 488 ofertami modeli przypisanymi do dostawców. Wybierz dostawcę, następnie model, a aplikacja uzupełni znany adres bazowy i protokół, jeśli są dostępne w katalogu. Możesz nadal ręcznie zmienić adres, model i protokół albo użyć własnego API.

Katalog pochodzi z [All AI Provider List](https://github.com/foisalislambd/all-ai-provider-list) i jest migawką danych zewnętrznych. Nie oznacza to 10 000 różnych dostawców ani gwarancji, że każdy endpoint działa lub że konto ma do niego dostęp. Zawsze przetestuj połączenie i sprawdź oficjalną dokumentację dostawcy.


### Odświeżanie listy modeli online

W konfiguracji API oraz w ustawieniach połączenia znajduje się przycisk **ODŚWIEŻ MODELE ONLINE**. Pobiera aktualny katalog dostawców i modeli z Models.dev oraz publiczną listę identyfikatorów modeli OpenRouter. Dane są zapisywane lokalnie w katalogu użytkownika, więc po odświeżeniu pozostają dostępne również przy kolejnym uruchomieniu. Do samego odświeżenia nie trzeba wpisywać klucza API; do używania płatnych lub prywatnych modeli nadal wymagany jest klucz i dostęp u danego dostawcy.

Źródła:
- [Models.dev API](https://models.dev/) — katalog modeli i dostawców.
- [OpenRouter Models API](https://openrouter.ai/api/v1/models) — bieżące identyfikatory modeli dostępnych przez OpenRouter.

Katalogi mogą zawierać modele archiwalne, preview albo wymagające osobnego dostępu. Dlatego aplikacja nie obiecuje, że każdy wpis zadziała na każdym koncie; po wyborze modelu należy użyć testu połączenia.


### Darmowe modele bez własnego klucza API

Dostawcy oznaczeni **FREE** są na początku listy. Katalog jest odświeżany online, a dostawca pojawia się tylko wtedy, gdy ma co najmniej jeden model do wyboru.

1. **BlockRun • FREE** — aktualna lista modeli z `billing_mode=free`, bez klucza i portfela. Katalog obejmuje m.in. modele NVIDIA Nemotron i Poolside; limit bezpłatnych żądań wynosi 10/min i 100/h na adres IP.
2. **GrexLabs • FREE** — ponad 20 modeli oznaczonych `:free` oraz `auto:free`; bez klucza API. Base URL: `https://www.grexlabs.in/api/v1`.
3. **Kilo AI Gateway • FREE** — dynamiczna lista modeli z końcówką `:free`; anonimowe żądania mają limit na adres IP. Base URL: `https://ai-gateway.kilo.ai/api/v1`.
4. **AI Horde • FREE** — wyświetla się tylko wtedy, gdy publiczny katalog zwróci aktywne modele społecznościowe. Odpowiedzi mogą czekać w kolejce; anonimowe żądania mają najniższy priorytet.

Nie dodajemy do tej sekcji usług wymagających płatności, portfela lub własnego klucza. Jeśli usługa nie udostępnia modelu albo jej katalog jest pusty, aplikacja ją ukrywa zamiast pokazywać niedziałającą pozycję. Przycisk **ODŚWIEŻ MODELE ONLINE** pobiera aktualne listy.


Po wybraniu dostawcy aplikacja uzupełnia nazwę połączenia, Base URL, protokół i pierwszą dostępną nazwę modelu. Nieobsługiwany, stary wpis Chipotle Pepper AI został usunięty, ponieważ jego adres nie był zgodny ze standardowym API OpenAI. Lista modeli oraz pole **Model ID** są osobne: możesz wybrać model z listy albo wpisać/zmienić jego identyfikator ręcznie. Pole **Nazwa połączenia** również można edytować. Ekrany konfiguracji API mają przewijanie, aby wszystkie pola i przycisk testu były dostępne na małym ekranie Termuxa.

Przycisk **TESTUJ API I POŁĄCZ** wykonuje prawdziwe krótkie zapytanie do wybranego modelu. Po błędzie aplikacja pokazuje szczegóły odpowiedzi HTTP lub problemu z połączeniem; ponawia wybrane błędy przejściowe, np. 429 i 5xx. Sam wybór modelu nie oznacza jeszcze, że usługa działa — trzeba przejść test.

Przycisk **ODŚWIEŻ MODELE ONLINE** aktualizuje dostępne listy. Gdy jeden katalog jest niedostępny, pozostałe dostawcy nadal mogą zostać odświeżeni. Jeśli endpoint z modelami nie odpowiada, pozostaje krótka lista zapasowa; nie jest ona gwarancją dostępności.

**Ważne:** to są zewnętrzne usługi, nie modele uruchomione lokalnie. Mogą mieć limity, kolejki, przerwy i zmieniać katalog. Przy trybie anonimowym adres IP może być objęty wspólnym limitem. Nie wysyłaj haseł, tokenów, danych prywatnych ani poufnego kodu. W szczególności Kilo informuje, że Auto Free może kierować zapytania do dostawców zapisujących prompty i odpowiedzi.
