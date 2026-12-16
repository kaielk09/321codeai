# 321 Code

**321 Code** to lekkie, lokalne środowisko pracy z AI dla Windows, uruchamiane bezpośrednio w CMD. Łączy rozmowę z modelem, analizę projektu, agenta przygotowującego zmiany, edytor kodu, bibliotekę modeli i narzędzia diagnostyczne w jednym, czarno-fioletowym interfejsie TUI.

> **Wersja:** 1.1.0  
> **Interfejs:** CMD / Textual  
> **System:** Windows  
> **Python:** 3.10+

## Wygląd i nawigacja

- Ciemny motyw z fiołkowymi akcentami, wyraźnymi stanami aktywnych elementów i spójnymi panelami.
- Boczne menu prowadzące do głównych obszarów pracy.
- Czytelny pasek połączenia pokazujący źródło i nazwę aktywnego modelu.
- Skróty klawiaturowe i nawigacja dostosowana do terminala.
- Interfejs pozostaje tekstowy — nie wymaga zewnętrznego monitora ani przeglądarki.

## Funkcje

| Obszar | Możliwości |
|---|---|
| **Chat** | Rozmowa z podłączonym modelem, lokalna historia i załączanie plików lub folderów. |
| **Agent** | Analiza wybranego projektu i przygotowywanie propozycji zmian. Zapis dopiero po zatwierdzeniu. |
| **Code** | Otwieranie, edycja i zapisywanie plików tekstowych w wybranym projekcie. |
| **Projects** | Przeglądanie struktury folderów i wykrywanie technologii na podstawie rozszerzeń plików. |
| **Models** | Katalogowanie lokalnych modeli GGUF. |
| **API** | Konfiguracja i test usług zgodnych z OpenAI Chat Completions. |
| **Terminal** | Ograniczony zestaw komend diagnostycznych z potwierdzeniem przed wykonaniem. |
| **Settings** | Limity kontekstu projektu i ustawienia zatwierdzania zmian. |
| **History** | Lokalny zapis ostatnich wiadomości. |

## Instalacja

1. Pobierz repozytorium jako ZIP i rozpakuj je.
2. Zainstaluj Python 3.10 lub nowszy.
3. Uruchom `install.bat`.
4. Po instalacji otwórz nowe okno CMD.

Instalator tworzy prywatne środowisko Pythona w `%LOCALAPPDATA%\\321Code`, instaluje zależności aplikacji i dodaje komendy do PATH użytkownika. Nie instaluje pakietów Pythona globalnie.

Uruchom aplikację:

```cmd
321 CODE
```

### Polecenia

| Polecenie | Działanie |
|---|---|
| `321 CODE` | Uruchamia środowisko. |
| `321 --version` | Pokazuje wersję. |
| `321 --doctor` | Wyświetla diagnostykę systemu i narzędzi. |
| `321 --reset-setup` | Otwiera ponownie konfigurator modelu. |

## Podłączanie modelu

Przy pierwszym uruchomieniu wybierz źródło:

### Lokalny GGUF
Wskaż istniejący plik `.gguf`. Aplikacja pobiera oficjalny runtime llama.cpp dla Windows x64 CPU, jeśli nie jest jeszcze zainstalowany, a następnie testuje odpowiedź modelu.

### Hugging Face
Wklej link do repozytorium lub pliku modelu. Jeżeli repozytorium zawiera kilka plików GGUF, wpisz dokładną nazwę. Token jest potrzebny tylko do modeli z ograniczonym dostępem.

### Zewnętrzne API
Podaj adres bazowy, nazwę modelu i opcjonalny klucz. Usługa musi obsługiwać endpoint `/chat/completions` zgodny z OpenAI Chat Completions.

## Bezpieczeństwo

- Agent nie zapisuje zmian bez osobnego zatwierdzenia.
- Proponowane ścieżki są sprawdzane pod kątem wyjścia poza folder projektu.
- Pliki środowiskowe, katalogi zależności i dowiązania symboliczne są blokowane w propozycjach agenta.
- Istniejące pliki są kopiowane do `.321code-backups` przed nadpisaniem.
- Wygenerowany kod nie jest automatycznie uruchamiany.
- Terminal udostępnia tylko ograniczoną listę komend diagnostycznych.
- Klucze API są przechowywane lokalnie w katalogu danych użytkownika. Nie umieszczaj ich w repozytorium.

## Prywatność

Przy użyciu lokalnego GGUF rozmowy pozostają na komputerze. Połączenie z zewnętrznym API wysyła zapytania do wybranej usługi. Internet jest potrzebny do pobrania modelu lub runtime'u llama.cpp.

## Wykrywane języki i narzędzia

Skaner rozpoznaje m.in. Python, Lua, JavaScript, TypeScript, Java, Kotlin, C, C++, C#, Rust, Go, Ruby, PHP, Swift, Dart, SQL, HTML, CSS, Vue, Svelte, PowerShell, Bash, Terraform i GraphQL. Wykrywanie odbywa się na podstawie rozszerzeń plików.

Diagnostyka może wykrywać Python, Node.js, npm, Java, .NET, Go, Rust, GCC, Clang, Lua, Ruby, PHP i Git.

## Znane ograniczenia

- Lokalny runtime llama.cpp jest obecnie przygotowany dla Windows x64 CPU; automatyczny dobór backendu CUDA/GPU nie jest jeszcze dostępny.
- Agent tworzy pełną zawartość plików, a nie zaawansowane patche różnicowe.
- API musi być zgodne z formatem OpenAI Chat Completions.
- Aplikacja jest rozwijanym projektem MVP; dostępność funkcji zależy od podłączonego modelu.

## Testy

Uruchom z katalogu repozytorium:

```cmd
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Odinstalowanie

Uruchom `uninstall.ps1` z katalogu repozytorium. Skrypt usuwa prywatne środowisko aplikacji i aliasy komend, ale nie usuwa projektów ani modeli przechowywanych poza katalogiem aplikacji.
