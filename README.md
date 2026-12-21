# 321 Code AI

321 Code AI to terminalowe środowisko programistyczne z **natywnym interfejsem C++20 / FTXUI** dla Windows CMD i Android Termux. Układ wybiera się przy uruchomieniu: boczna nawigacja na laptopie oraz kompaktowe, trzyrzędowe zakładki w Termux. Kolory łączą morski turkus, stalowy błękit, grafit i ciepły bursztyn; subtelny wskaźnik statusu jest animowany.

## Funkcje interfejsu

- **Konfigurator AI** — dostawcy API, wyszukiwanie modeli, własny endpoint, Hugging Face i lokalne pliki GGUF.
- **Workspace** — Overview, Chat, Agent, Code Editor, Projects, Models, API Connections, Terminal, History, Settings i Roblox Studio.
- **Backend** — backend_rpc.py łączy C++ UI z istniejącymi usługami Pythona: katalogiem modeli, klientem API, historią, projektami i bezpiecznym agentem.
- **Bezpieczne zmiany projektu** — agent przygotowuje propozycję; zapis następuje dopiero po osobnym zatwierdzeniu.
- **Odłączanie modelu** — odłącza aktywne połączenie, ale nie kasuje plików z biblioteki.

Interfejs użytkownika działa w C++/FTXUI. Python jest usługową warstwą backendu i nie uruchamia starego GUI Textual. Opcjonalny most MCP jest osobnym procesem lokalnym, aby sesje narzędzi nie znikały po pojedynczym żądaniu.

## Windows CMD

Wymagany Python 3.10+ oraz Python Launcher (py).

1. Pobierz repozytorium i rozpakuj je.
2. Uruchom install.bat.
3. Otwórz nowe CMD i wpisz:

~~~cmd
321 code
~~~

Instalator przygotowuje prywatne środowisko backendu, pobiera gotowy plik C++ x64 z GitHub Releases i konfiguruje polecenie 321.

## Android Termux

W Termux wpisz:

~~~bash
pkg update -y
pkg install -y curl
curl -fsSL https://raw.githubusercontent.com/kaielk09/321codeai/main/install-termux.sh -o install-321.sh
bash install-321.sh
~~~

Instalator pobiera gotowy plik C++ ARM64 z GitHub Releases. Nie kompiluje kodu na telefonie. Python dostarcza backend, a ekran i nawigacja pozostają w C++.

Uruchamianie:

~~~bash
321 code
~~~

Dodatkowy pakiet MCP dla Roblox Studio (opcjonalny):

~~~bash
321 mcp-install
~~~

Odinstalowanie:

~~~bash
321 uninstall
~~~

## Nawigacja

- Laptop / CMD: wybierz sekcję w bocznym menu strzałkami ↑ / ↓ i zatwierdź Enterem.
- Telefon / Termux: wybierz zakładkę w jednym z trzech rzędów.
- Przewijanie długich ekranów: strzałki i przewijanie terminala.
- Wyjście: przycisk WYJDŹ.

## Ograniczenia platform

- API, chat, historia, projekty, edytor, agent i diagnostyka korzystają ze wspólnego backendu.
- Lokalna aktywacja GGUF korzysta z llama.cpp: runtime Windows x64 jest pobierany przy pierwszym uruchomieniu, a paczka Termux zawiera natywny `llama-server` ARM64.
- Roblox Studio MCP ma natywny ekran C++ do konfiguracji serwera, wykrywania narzędzi, wywołań i rozłączania. Utrzymywany proces mostu działa lokalnie; wymagany jest opcjonalny pakiet Python `mcp` oraz zaufany serwer MCP.
- Terminal wykonuje tylko ograniczoną listę komend diagnostycznych.

## Struktura projektu

- cpp-ui/ — natywny interfejs C++20 / FTXUI.
- backend_rpc.py — most JSON RPC używany przez interfejs C++.
- main.py — współdzielone funkcje projektu, bezpieczeństwa agenta i runtime llama.cpp; stare GUI Textual nie jest uruchamiane przez instalatory.
- api_client.py — klient OpenAI-compatible, Anthropic, Gemini, Ollama i AI Horde.
- api_catalog.py + api_catalog.json — katalog dostawców i modeli oraz odświeżanie list online.
- mcp_integration.py — opcjonalna biblioteka MCP dla starszego przepływu Roblox Studio.
- tests/ — testy backendu i bezpieczeństwa ścieżek.

## Testy

~~~bash
python -m pip install -e .
python -m pip install "mcp>=1.2,<2"  # opcjonalnie, dla Roblox Studio MCP
python -m unittest discover -s tests -v
~~~

## Budowanie C++

GitHub Actions buduje osobne paczki dla Windows x64 i Android ARM64. Instalatory pobierają pliki z tagów windows-latest i termux-latest.

~~~bash
cmake -S cpp-ui -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
~~~
