#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

APP_HOME="$HOME/.local/share/321code"
BIN_DIR="${PREFIX:?Termux PREFIX is not set}/bin"
SCRIPT_PATH="$BIN_DIR/321"

fail() {
  echo
  echo "❌ Instalacja nie powiodła się."
  echo "Sprawdź komunikat błędu powyżej i uruchom instalator ponownie."
  exit 1
}
trap fail ERR

if [ -z "${TERMUX_VERSION:-}" ] && [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator działa tylko w Termux na Androidzie."
  exit 1
fi

echo
echo "╔══════════════════════════════════════╗"
echo "║       🚀 321 CODE • TERMUX SETUP      ║"
echo "╚══════════════════════════════════════╝"
echo
echo "1/4 • Aktualizacja pakietów i instalacja Pythona..."
pkg update -y
pkg install -y python python-pip

echo
echo "2/4 • Kopiowanie aplikacji..."
mkdir -p "$APP_HOME" "$BIN_DIR"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for file in main.py mcp_integration.py api_client.py api_catalog.py api_catalog.json termux_mode.py requirements.txt; do
  if [ ! -f "$ROOT/$file" ]; then
    echo "Brakuje pliku: $ROOT/$file"
    exit 1
  fi
  cp "$ROOT/$file" "$APP_HOME/$file"
done
mkdir -p "$APP_HOME/vendor"

echo
echo "3/4 • Instalowanie bibliotek..."
python -m pip install --disable-pip-version-check --no-warn-script-location --target "$APP_HOME/vendor" -r "$APP_HOME/requirements.txt"
PYTHONPATH="$APP_HOME/vendor" python -m py_compile "$APP_HOME/main.py" "$APP_HOME/mcp_integration.py" "$APP_HOME/api_client.py" "$APP_HOME/api_catalog.py" "$APP_HOME/termux_mode.py"

echo
echo "4/4 • Tworzenie komendy 321..."
cat > "$SCRIPT_PATH" <<'WRAPPER'
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

APP_HOME="$HOME/.local/share/321code"
SELF="${PREFIX:?Termux PREFIX is not set}/bin/321"
ACTION="${1:-}"
ACTION="$(printf '%s' "$ACTION" | tr '[:upper:]' '[:lower:]')"

if [ "$ACTION" = "uninstall" ]; then
  rm -f "$SELF"
  rm -rf "$APP_HOME"
  echo "✅ 321 Code został odinstalowany."
  exit 0
fi

if [ "$ACTION" != "code" ]; then
  echo "Użycie: 321 CODE"
  echo "Odinstalowanie: 321 uninstall"
  exit 2
fi

shift
if [ ! -f "$APP_HOME/main.py" ]; then
  echo "Nie znaleziono instalacji. Uruchom ponownie instalator."
  exit 1
fi
cd "$APP_HOME"
export PYTHONPATH="$APP_HOME/vendor${PYTHONPATH:+:$PYTHONPATH}"
exec python "$APP_HOME/main.py" --plain "$@"
WRAPPER
chmod 755 "$SCRIPT_PATH"

echo
echo "✅ Instalacja zakończona!"
echo "Teraz 321 Code zostanie uruchomiony."
echo "Później możesz uruchamiać go komendą: 321 CODE"
echo "Odinstalowanie: 321 uninstall"
echo
hash -r
trap - ERR
"$SCRIPT_PATH" CODE
