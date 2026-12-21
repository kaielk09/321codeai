#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
BIN_DIR="\${PREFIX:?Termux PREFIX is not set}/bin"
WRAPPER="$BIN_DIR/321"
SOURCE_URL="https://codeload.github.com/kaielk09/321codeai/tar.gz/refs/heads/main"
fail() { echo; echo "Instalacja 321 Code nie powiodła się. Sprawdź komunikat błędu powyżej."; exit 1; }
trap fail ERR
if [ ! -d "/data/data/com.termux/files/usr" ]; then echo "Ten instalator działa tylko w Termux."; exit 1; fi
pkg update -y
pkg install -y python curl tar
tmp="$(mktemp -d)"
backup="$APP_HOME.backup"
trap 'rm -rf "$tmp"' EXIT
echo "Pobieranie pełnego projektu 321 Code AI..."
curl -fL --retry 3 --retry-delay 2 "$SOURCE_URL" -o "$tmp/source.tar.gz"
mkdir -p "$tmp/source"
tar -xzf "$tmp/source.tar.gz" -C "$tmp/source"
source_dir="$(find "$tmp/source" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
test -n "$source_dir"
test -s "$source_dir/main.py"
test -s "$source_dir/api_client.py"
echo "Przygotowywanie środowiska Python..."
rm -rf "$backup"
if [ -d "$APP_HOME" ]; then mv "$APP_HOME" "$backup"; fi
mkdir -p "$(dirname "$APP_HOME")"
if ! mv "$source_dir" "$APP_HOME"; then
  rm -rf "$APP_HOME"
  [ ! -d "$backup" ] || mv "$backup" "$APP_HOME"
  exit 1
fi
if ! python -m venv "$APP_HOME/.venv"; then
  rm -rf "$APP_HOME"; [ ! -d "$backup" ] || mv "$backup" "$APP_HOME"
  echo "Nie udało się utworzyć środowiska Python."; exit 1
fi
if ! "$APP_HOME/.venv/bin/python" -m pip install --upgrade pip; then
  rm -rf "$APP_HOME"; [ ! -d "$backup" ] || mv "$backup" "$APP_HOME"; exit 1
fi
if ! "$APP_HOME/.venv/bin/python" -m pip install -e "$APP_HOME"; then
  rm -rf "$APP_HOME"; [ ! -d "$backup" ] || mv "$backup" "$APP_HOME"; exit 1
fi
mkdir -p "$BIN_DIR"
cat > "$tmp/321" <<'WRAPPER'
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
ACTION="$(printf '%s' "\${1:-}" | tr '[:upper:]' '[:lower:]')"
if [ "$ACTION" = "uninstall" ]; then
  rm -f "\${PREFIX:?}/bin/321"
  rm -rf "$APP_HOME"
  echo "321 Code odinstalowany."
  exit 0
fi
if [ "$ACTION" = "--version" ] || [ "$ACTION" = "-v" ]; then
  echo "321 Code AI 1.0.0 (pełny interfejs Textual)"
  exit 0
fi
if [ "$ACTION" = "code" ]; then shift; fi
if [ ! -x "$APP_HOME/.venv/bin/python" ] || [ ! -f "$APP_HOME/main.py" ]; then
  echo "Nie znaleziono pełnej aplikacji. Uruchom ponownie instalator."
  exit 1
fi
exec "$APP_HOME/.venv/bin/python" "$APP_HOME/main.py" CODE --tui "$@"
WRAPPER
install -m 755 "$tmp/321" "$WRAPPER"
rm -rf "$backup"
trap - ERR
echo
echo "Zainstalowano pełną aplikację 321 Code AI."
echo "Dostępne są oba ekrany: konfigurator modelu i główny workspace."
echo "Uruchom: 321 code"
echo "Odinstaluj: 321 uninstall"
