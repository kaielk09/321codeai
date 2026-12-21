# 321 Code AI

321 Code AI to terminalowe środowisko programistyczne z pełnym interfejsem Textual. Aplikacja ma dwa główne ekrany:
- **Konfigurator AI** — trzy zakładki: lokalny GGUF, katalog dostawców API oraz Hugging Face.
- **Workspace** — Chat, Agent, Code Editor, Projects, Models, API Connections, Terminal, Settings, History i Roblox Studio (MCP).

Główną aplikacją jest `main.py` wraz z modułami `api_client.py`, `api_catalog.py` i `mcp_integration.py`. Interfejs C++ w `cpp-ui/` jest eksperymentalnym szkieletem i nie zastępuje jeszcze funkcji Pythona. Domyślne instalatory uruchamiają pełną aplikację Textual.

## Windows CMD

Wymagany Python 3.10+ oraz Python Launcher (`py`).

1. Pobierz repozytorium i rozpakuj je.
2. Uruchom `install.bat`.
3. Otwórz nowe CMD i wpisz:

```cmd
321 code
```

Instalator pobiera źródła z GitHub, tworzy środowisko Python w `%LOCALAPPDATA%\321Code\app\.venv` i instaluje zależności. Nie kompiluje C++.

## Android Termux

W Termux wpisz:

```bash
pkg update -y
pkg install -y curl
curl -fsSL https://raw.githubusercontent.com/kaielk09/321codeai/main/install-termux.sh -o install-321.sh
bash install-321.sh
```

Instalator pobiera pełny projekt i instaluje Textual. MCP pozostaje opcjonalny, ponieważ jego zależności mogą wymagać kompilacji Rust niedostępnej w niektórych środowiskach Termux. Nie buduje C++ ani nie kompiluje aplikacji na telefonie.

Uruchamianie:

```bash
321 code
```

Odinstalowanie:

```bash
321 uninstall
```

Na Termux konfigurator domyślnie otwiera zakładkę API. Funkcje wymagające Windows (lokalny silnik GGUF, okna wyboru plików i Roblox Studio na komputerze) pozostają niedostępne na Androidzie.

## Struktura projektu

- `main.py` — pełny interfejs Textual, konfigurator i workspace.
- `api_client.py` — klient protokołów OpenAI-compatible, Anthropic, Gemini, Ollama i AI Horde.
- `api_catalog.py` + `api_catalog.json` — katalog dostawców i modeli oraz odświeżanie list online.
- `mcp_integration.py` — opcjonalny klient MCP dla Roblox Studio. Na wspieranym komputerze można doinstalować go poleceniem `python -m pip install '.[mcp]'`.
- `termux_mode.py` — prosty tryb tekstowy dla telefonów / klawiatur ekranowych.
- `cpp-ui/` — eksperymentalny interfejs FTXUI; ekrany nie mają jeszcze pełnego backendu.
- `tests/` — testy funkcji projektu.

## Testy

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Budowanie C++

Workflowy GitHub Actions nadal budują eksperymentalne binaria C++ dla Windows x64 i Android ARM64. Nie są używane przez domyślne instalatory, dopóki C++ nie osiągnie zgodności funkcji z pełną aplikacją Textual.
