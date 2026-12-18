# 321 Code

**321 Code** to uniwersalne środowisko programistyczne AI działające w terminalu Windows CMD oraz Android Termux. Łączy czat z modelem, pracę na plikach projektu, agenta programistycznego, edytor kodu i diagnostykę komputera — w jednym, czarno-fioletowym interfejsie.

> **Dla kogo?** Dla programistów, osób uczących się programowania, hobbystów i zespołów. Każdy użytkownik konfiguruje własny model, folder projektu i ustawienia.

## Najważniejsze możliwości

| Obszar | Co oferuje |
|---|---|
| **Czat AI** | Rozmowa z modelem, załączanie plików i folderów, lokalna historia do 80 ostatnich wiadomości. |
| **Agent programistyczny** | Analiza projektu i przygotowywanie propozycji zmian. Zapis dopiero po zatwierdzeniu. |
| **Edytor kodu** | Otwieranie, edycja i zapisywanie plików w wybranym projekcie. |
| **Projekty** | Przeglądanie struktury repozytorium i wykrywanie używanych technologii. |
| **Biblioteka modeli** | Dodawanie i katalogowanie lokalnych modeli GGUF. |
| **Połączenie API** | Konfiguracja i test usług zgodnych z OpenAI Chat Completions. |
| **Terminal** | Ograniczony zestaw komend diagnostycznych. |
| **Diagnostyka** | Informacje o systemie, procesorze, RAM, GPU i wykrytych narzędziach programistycznych. |

## Instalacja

1. Pobierz repozytorium jako ZIP i rozpakuj je albo sklonuj przez Git.
2. Zainstaluj Python 3.10 lub nowszy.
3. Uruchom plik `install.bat`.
4. Po zakończeniu instalacji zamknij i ponownie otwórz CMD.

Instalator tworzy prywatne środowisko Pythona w `%LOCALAPPDATA%\\321Code\\runtime`, instaluje zależności aplikacji i dodaje komendę uruchamiającą do PATH użytkownika. Nie instaluje pakietów globalnie.

Uruchom środowisko:

```cmd
321 CODE
```

### Polecenia

| Polecenie | Działanie |
|---|---|
| `321 CODE` | Uruchamia środowisko programistyczne. |
| `321 --version` | Wyświetla wersję. |
| `321 --doctor` | Pokazuje diagnostykę komputera i instalacji. |
| `321 --reset-setup` | Ponownie otwiera konfigurator źródła AI. |


## Uruchamianie na Androidzie (Termux)

321 Code może działać bezpośrednio w terminalu Termux. Nie potrzebujesz komputera ani osobnego GUI.

1. Zainstaluj aplikację Termux z zaufanego źródła, np. F-Droid lub oficjalnego repozytorium Termux.
2. Otwórz Termux i wklej:

```bash
pkg update -y
pkg install -y git python
git clone https://github.com/kaielk09/321codeai.git
cd 321codeai
bash install-termux.sh
```

Po pierwszej instalacji uruchamiaj program ponownie poleceniem:

```bash
cd ~/321codeai
bash start-termux.sh
```

Diagnostyka w Termux:

```bash
bash start-termux.sh --doctor
```

**Ważne ograniczenia Androida:** interfejs, czat przez API, praca na plikach i agent projektowy działają w terminalu. Wybieranie plików przez okna systemowe Windows jest zastąpione ręcznym wpisywaniem ścieżek, np. `/storage/emulated/0/Download/projekt` (dostęp do pamięci telefonu może wymagać polecenia `termux-setup-storage`). Lokalny silnik GGUF/Hugging Face z obecnej wersji jest dostępny tylko na Windows — w Termux wybierz połączenie API. MCP pozostaje opcjonalnym dodatkiem; serwery STDIO muszą być zgodne z Androidem/Termux.


## Konfiguracja modelu AI

Przy pierwszym uruchomieniu wybierz jedno ze źródeł:

### 1. Lokalny plik GGUF
Wskaż plik `.gguf` znajdujący się na komputerze. 321 Code przygotuje lokalny silnik llama.cpp dla Windows x64 CPU.

### 2. Hugging Face
Wklej link do repozytorium lub pliku modelu. Jeśli repozytorium zawiera kilka wariantów GGUF, wpisz dokładną nazwę pliku. Token jest potrzebny tylko do modeli z ograniczonym dostępem.

### 3. Zewnętrzne API
Opcjonalnie skonfiguruj usługę zgodną z formatem OpenAI Chat Completions, podając adres bazowy, nazwę modelu i — jeśli jest wymagany — klucz API.

**Prywatność:** przy korzystaniu z lokalnego GGUF rozmowy i model pozostają na komputerze. Zapytania nie są wysyłane do usługi AI w chmurze. Internet jest potrzebny do pobrania modelu lub silnika. Zewnętrzne API jest używane dopiero po jego świadomym skonfigurowaniu.

## Obsługiwane technologie

Skaner projektu rozpoznaje m.in. Python, Lua, JavaScript, TypeScript, Java, Kotlin, Scala, C, C++, C#, F#, Rust, Go, Ruby, PHP, Swift, Dart, R, Julia, Elixir, Erlang, Haskell, Perl, Shell, PowerShell, HTML, CSS, SCSS, Vue, Svelte, Astro, SQL, Terraform, GraphQL oraz popularne formaty konfiguracyjne.

Wykrywanie języków odbywa się na podstawie rozszerzeń plików. Repozytorium może zawierać kilka języków jednocześnie.

## Bezpieczeństwo pracy z projektami

- Agent proponuje zmiany wyłącznie w obrębie wybranego projektu.
- Ścieżki wychodzące poza projekt, pliki środowiskowe i dowiązania symboliczne są blokowane.
- Przed nadpisaniem istniejących plików tworzone są kopie w `.321code-backups`.
- Zmiany agenta wymagają zatwierdzenia.
- Edytor zapisuje pliki wyłącznie wewnątrz wybranego folderu projektu.
- Wygenerowany kod nie jest uruchamiany automatycznie.
- Klucze API są przechowywane lokalnie w katalogu danych użytkownika. Nie dodawaj ich do repozytorium.

## Diagnostyka i wymagania

Polecenie `321 --doctor` wyświetla profil systemu oraz wykryte narzędzia, np. Python, Node.js, Java, .NET, Go, Rust, GCC, Lua i Git.

- **System:** Windows lub Android przez Termux (Linux).
- **Interfejs:** terminal tekstowy oparty na Textual.
- **Python:** 3.10 lub nowszy.
- **Lokalne modele:** GGUF przez llama.cpp Windows x64 CPU; na Termux w tej wersji użyj API.

Wykrywanie karty graficznej jest dostępne w diagnostyce, ale automatyczny dobór silnika CUDA/GPU nie jest jeszcze zaimplementowany. Obecny lokalny runtime korzysta z CPU. Obsługa Android Termux jest dostępna dla czatu API, pracy na plikach i agenta. macOS nie jest jeszcze oficjalnie obsługiwany.

## Aktualne ograniczenia

321 Code jest rozwijanym projektem MVP. Agent tworzy propozycje pełnej zawartości plików JSON; zaawansowane patche i podgląd różnic linia po linii są jeszcze do rozbudowania. API obsługuje endpointy zgodne z OpenAI Chat Completions.

## Odinstalowanie

Uruchom w folderze projektu:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File uninstall.ps1
```

Skrypt usuwa prywatne środowisko aplikacji i aliasy komend. Nie usuwa folderów projektów ani modeli zapisanych poza prywatnym katalogiem aplikacji.


## Opcjonalny dodatek MCP (w tym Roblox)

321 Code może łączyć się z serwerami Model Context Protocol (MCP). MCP jest dodatkiem — nie jest wymagany do uruchomienia programu ani do zwykłego czatu.

1. Zainstaluj podstawowe zależności: `pip install -r requirements.txt`.
2. Tylko jeśli chcesz używać MCP, doinstaluj je: `pip install "mcp>=1.2,<2"` (albo `pip install -e ".[mcp]"`). MCP nie jest zależnością podstawową.
3. Skopiuj `mcp_servers.example.json` do `mcp_servers.json` i wpisz konfigurację serwera.
4. Uruchom 321 Code, otwórz **MCP / Roblox**, wskaż plik JSON i kliknij **Wczytaj JSON i połącz serwery**.
5. Dostępne narzędzia zostaną wyświetlone w panelu. Możesz też nadal dodać pojedynczy serwer ręcznie.

Przykład konfiguracji STDIO:

```json
{
  "mcpServers": {
    "roblox-studio": {
      "command": "npx",
      "args": ["-y", "NAZWA_PAKIETU_SERWERA_MCP"],
      "env": {}
    }
  }
}
```

Dla serwera Streamable HTTP użyj zamiast `command` i `args` pola `url`, np. `"url": "http://127.0.0.1:3000/mcp"`, opcjonalnie z `headers`.

**Roblox:** wpisz dane serwera MCP przeznaczonego do Roblox Studio. 321 Code nie instaluje automatycznie nieznanych serwerów Roblox ani nie zakłada, że każdy serwer MCP obsługuje Roblox.

**Bezpieczeństwo:** połączenie z serwerem może uruchomić lokalny program (STDIO) albo wysłać żądania do zdalnego serwera (HTTP). Łącz się wyłącznie z serwerami, którym ufasz. Samo połączenie pobiera listę narzędzi; nie wykonuje ich automatycznie.
