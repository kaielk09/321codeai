# 321 Code

**321 Code** to terminalowe środowisko programistyczne AI dla Windows CMD i Android Termux. Interfejs ma nowy, wielokolorowy ciemny wygląd: turkus, błękit, zieleń, bursztyn i fioletowe detale. 🚀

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

Instalator doinstaluje pakiety Python i pip, pobierze biblioteki do prywatnego katalogu aplikacji, utworzy komendę `321` i **uruchomi aplikację automatycznie po zakończeniu instalacji**. Następnym razem wpisz `321 CODE`.

Po instalacji z dowolnego katalogu:

~~~bash
321 code
~~~

Odinstalowanie:

~~~bash
321 uninstall
~~~

Instalator kopiuje aplikację do katalogu ~/.local/share/321code, przygotowuje środowisko Python i dodaje komendę 321 do katalogu $PREFIX/bin. Program startuje dopiero po wpisaniu 321 code.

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
- **Termux:** działa interfejs, czat przez skonfigurowane API, praca na plikach i agent. Lokalny silnik GGUF nie jest obecnie obsługiwany w tej wersji.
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


### Modele FREE bez klucza API

W wyszukiwarce dostawców jest pozycja **🆓 FREE • GrexLabs (bez klucza API)**. Po jej wybraniu 321 Code AI:
- ustawia automatycznie adres API i protokół,
- pobiera listę modeli oznaczonych `:free` oraz `auto:free`,
- czyści pole klucza API (nie wysyła nagłówka Authorization),
- pozwala użyć przycisku **TESTUJ API I POŁĄCZ** tak samo jak przy zwykłym API.

Przycisk **ODŚWIEŻ MODELE ONLINE** aktualizuje listę darmowych modeli. Gdy katalog online jest niedostępny, aplikacja zachowuje krótką listę modeli zapasowych, a nie udaje, że pobrała pełny katalog.

**Ważne:** bezpłatny dostęp jest usługą zewnętrznego dostawcy GrexLabs, a nie lokalnym modelem. Według jego dokumentacji modele `:free` nie wymagają konta ani klucza, ale ruch anonimowy ma limity zależne od adresu IP (m.in. limit dzienny). Dostępność i limity mogą się zmienić. Treść rozmowy jest wysyłana do tego dostawcy, więc nie wpisuj haseł, tokenów, danych prywatnych ani poufnego kodu.

Dokumentacja dostawcy: [API](https://grexlabs.in/docs) · [katalog modeli](https://grexlabs.in/models) · [limity i FAQ](https://www.grexlabs.in/faq).
