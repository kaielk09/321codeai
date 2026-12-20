# 321 Code AI

321 Code AI udostępnia terminalowy interfejs C++ (FTXUI) dla Windows CMD i Android Termux. Nie otwiera osobnego okna desktopowego.

## Instalacja Windows CMD

1. Pobierz repozytorium i rozpakuj je.
2. Uruchom `install.bat`.
3. Otwórz nowe okno CMD i wpisz:

```cmd
321 code
```

Instalator pobiera gotowy plik EXE z GitHub Releases. Nie wymaga instalowania Pythona ani kompilatora na komputerze.

## Instalacja Android Termux

W Termux wpisz:

```bash
pkg update -y
pkg install -y curl
curl -fsSL https://raw.githubusercontent.com/kaielk09/321codeai/main/install-termux.sh -o install-321.sh
bash install-321.sh
```

Instalator pobiera gotowy program C++ ARM64 z GitHub Releases. Kompilacja odbywa się w GitHub Actions, a nie na telefonie. Wymagany jest Termux na Androidzie ARM64.

Uruchamianie:

```bash
321 code
```

Odinstalowanie:

```bash
321 uninstall
```

## Budowanie

GitHub Actions buduje osobne pliki:
- Windows x64: `windows-latest` → `321-code-ui-windows-x64.zip`
- Android ARM64: `termux-latest` → `321-code-ui-aarch64.tar.gz`

Workflowy uruchamiają się po zmianach w `cpp-ui/**` lub ręcznie z zakładki Actions.

## Aktualny zakres funkcji

Interfejs C++ zawiera nawigację i ekrany robocze, listę lokalnych plików modeli oraz potwierdzanie odłączenia aktywnego modelu. Część ekranów (m.in. AI Chat, Agent, edytor, projekty i połączenia API) jest nadal szkieletem interfejsu — nie są jeszcze podłączone do backendu AI. Samo zbudowanie programu nie oznacza, że te funkcje już działają.

Projekt używa C++20 i FTXUI. FTXUI jest pobierane przez CMake podczas budowania na GitHub Actions.
