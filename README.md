# 321 Code

**321 Code AI** to środowisko programistyczne AI dla Windows CMD i Android Termux. Windows używa dopracowanego, ciemnego interfejsu w stylu grafitowo-fioletowym. Termux uruchamia lekki tryb tekstowy, który przyjmuje zwykłe wpisywanie z klawiatury telefonu. 🚀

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

Instalator tworzy prywatne środowisko Pythona i dodaje komendę do PATH użytkownika. Nie uruchamia aplikacji automatycznie.

## Android Termux

Otwórz Termux i wpisz:

~~~bash
pkg update -y
pkg install -y git
git clone --depth 1 https://github.com/kaielk09/321codeai.git
cd 321codeai
bash install-termux.sh
~~~

Instalator doinstaluje pakiety Python i pip, pobierze biblioteki do prywatnego katalogu aplikacji, utworzy komendę `321` i **uruchomi mobilny czat tekstowy automatycznie po zakończeniu instalacji**. Tryb tekstowy używa standardowego pola terminala `input()`, zamiast mobilnych pól interfejsu Textual. Następnym razem wpisz `321 CODE`.

Po instalacji z dowolnego katalogu:

~~~bash
321 code
~~~

Odinstalowanie:

~~~bash
321 uninstall
~~~

Instalator kopiuje aplikację do katalogu ~/.local/share/321code, instaluje biblioteki i dodaje komendę 321 do katalogu $PREFIX/bin. Po instalacji uruchamia aplikację automatycznie.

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
- 🔌 Opcjonalna integracja MCP.

## Połączenia API

W konfiguratorze wybierz protokół API i podaj Base URL, nazwę modelu oraz klucz (jeśli dostawca go wymaga):

- `openai-compatible` — OpenAI oraz usługi zgodne z Chat Completions, np. OpenRouter, Groq, Together, DeepSeek, Mistral, Fireworks, vLLM i wiele bramek lokalnych.
- `anthropic` — Anthropic Messages API.
- `gemini` — Google Gemini API.
- `ollama` — natywne API Ollama (`/api/chat`).

Dla innego dostawcy sprawdź, czy oferuje protokół OpenAI-compatible. Jeśli używa własnego formatu, potrzebny będzie osobny adapter.

## Modele i ograniczenia

- **Windows:** lokalny plik GGUF może być uruchamiany przez llama.cpp CPU. Automatyczny dobór CUDA/GPU nie jest jeszcze dostępny.
- **Termux:** domyślnie uruchamia tryb mobilny oparty na zwykłym terminalowym wpisywaniu tekstu. Obsługuje czat API, zmianę dostawcy/modelu i lokalną historię rozmów. Interfejs Textual można wymusić poleceniem `321 CODE --tui`. Lokalny silnik GGUF nie jest obecnie obsługiwany w tej wersji.
- Klucz API jest wymagany tylko wtedy, gdy wybrana usługa API go wymaga. Lokalny model na Windows nie potrzebuje klucza API.
- W Termux może być potrzebne polecenie termux-setup-storage, aby uzyskać dostęp do plików telefonu.

## Bezpieczeństwo

Agent przygotowuje propozycje zmian i wymaga zatwierdzenia. Nie uruchamia wygenerowanego kodu automatycznie. Łącz się wyłącznie z zaufanymi serwerami MCP.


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

Dostawcy oznaczeni 🆓 są sortowani na samej górze listy:

1. **AI Horde** — bezpłatna, społecznościowa pula modeli; aplikacja używa anonimowego dostępu bez konta i własnego klucza. Lista modeli jest pobierana z aktywnych modeli online. Żądania mogą długo czekać, bo obsługują je komputery wolontariuszy; anonimowe żądania mają najniższy priorytet.
2. **GrexLabs** — modele z identyfikatorem `:free` i `auto:free`; adres `https://www.grexlabs.in/api/v1`.
3. **Kilo AI Gateway** — anonimowy dostęp do modeli oznaczonych `:free`; adres `https://ai-gateway.kilo.ai/api/v1`. Lista jest pobierana z publicznego katalogu Kilo.

AI Horde korzysta z publicznego trybu anonimowego (identyfikator techniczny `0000000000`), a nie z prywatnego klucza użytkownika. Darmowe limity mogą być współdzielone, a dostępność modeli zależy od aktywnych wolontariuszy. GrexLabs i Kilo zmieniają swoje listy modeli, dlatego należy je odświeżać.
LLM7.io pozostaje na zwykłej liście dostawców, ale nie jest oznaczany jako API bez klucza — wymaga tokenu API.

Po wybraniu dostawcy aplikacja uzupełnia nazwę połączenia, Base URL, protokół i pierwszą dostępną nazwę modelu. Nieobsługiwany, stary wpis Chipotle Pepper AI został usunięty, ponieważ jego adres nie był zgodny ze standardowym API OpenAI. Lista modeli oraz pole **Model ID** są osobne: możesz wybrać model z listy albo wpisać/zmienić jego identyfikator ręcznie. Pole **Nazwa połączenia** również można edytować. Ekrany konfiguracji API mają przewijanie, aby wszystkie pola i przycisk testu były dostępne na małym ekranie Termuxa.

Przycisk **TESTUJ API I POŁĄCZ** wykonuje prawdziwe krótkie zapytanie do wybranego modelu. Po błędzie aplikacja pokazuje szczegóły odpowiedzi HTTP lub problemu z połączeniem; ponawia wybrane błędy przejściowe, np. 429 i 5xx. Sam wybór modelu nie oznacza jeszcze, że usługa działa — trzeba przejść test.

Przycisk **ODŚWIEŻ MODELE ONLINE** aktualizuje dostępne listy. Gdy jeden katalog jest niedostępny, pozostałe dostawcy nadal mogą zostać odświeżeni. Jeśli endpoint z modelami nie odpowiada, pozostaje krótka lista zapasowa; nie jest ona gwarancją dostępności.

**Ważne:** to są zewnętrzne usługi, nie modele uruchomione lokalnie. Mogą mieć limity, kolejki, przerwy i zmieniać katalog. Przy trybie anonimowym adres IP może być objęty wspólnym limitem. Nie wysyłaj haseł, tokenów, danych prywatnych ani poufnego kodu. W szczególności Kilo informuje, że Auto Free może kierować zapytania do dostawców zapisujących prompty i odpowiedzi.


## Dostawcy FREE

Lista modeli jest pobierana na żywo. BlockRun, GrexLabs i Kilo udostępniają bezpłatne modele bez klucza API; AI Horde jest pokazywany tylko wtedy, gdy są aktywne modele. Aplikacja ukrywa dostawców z pustą listą modeli.
