#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

APP_HOME="$HOME/.local/share/321code"
VENV="$APP_HOME/.venv"
BIN_DIR="${PREFIX:?Termux PREFIX is not set}/bin"
SCRIPT_PATH="$BIN_DIR/321"

fail() {
  echo
  echo "❌ Instalacja GUI 321 Code nie powiodła się."
  echo "Sprawdź błąd powyżej i uruchom instalator ponownie."
  exit 1
}
trap fail ERR

if [ -z "${TERMUX_VERSION:-}" ] && [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator działa tylko w Termux na Androidzie."
  exit 1
fi

echo
echo "╔════════════════════════════════════════════╗"
echo "║       321 CODE • PEŁNE GUI TERMUX          ║"
echo "╚════════════════════════════════════════════╝"
echo
echo "1/5 • Instalacja Pythona i pip..."
pkg update -y
pkg install -y python python-pip

echo
echo "2/5 • Kopiowanie pełnej aplikacji..."
mkdir -p "$APP_HOME" "$BIN_DIR"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for file in main.py mcp_integration.py api_client.py api_catalog.py api_catalog.json; do
  if [ ! -f "$ROOT/$file" ]; then
    echo "Brakuje pliku: $ROOT/$file"
    exit 1
  fi
  cp "$ROOT/$file" "$APP_HOME/$file"
done

echo
echo "3/5 • Przygotowanie środowiska Python..."
if [ ! -x "$VENV/bin/python" ]; then
  rm -rf "$VENV"
  python -m venv "$VENV"
fi
if ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
  "$VENV/bin/python" -m ensurepip --upgrade
fi

echo
echo "4/5 • Instalacja pełnego GUI (Textual)..."
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install "textual>=1.0,<2.0"
"$VENV/bin/python" -m pip check

echo
echo "5/5 • Tworzenie komendy 321..."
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
  echo "321 Code został odinstalowany."
  exit 0
fi

if [ "$ACTION" != "code" ]; then
  echo "Użycie: 321 CODE"
  echo "Odinstalowanie: 321 uninstall"
  exit 2
fi

shift
if [ ! -x "$APP_HOME/.venv/bin/python" ] || [ ! -f "$APP_HOME/main.py" ]; then
  echo "Brakuje pełnej instalacji GUI. Uruchom ponownie instalator."
  exit 1
fi
cd "$APP_HOME"
exec "$APP_HOME/.venv/bin/python" "$APP_HOME/main.py" CODE --tui "$@"
WRAPPER
chmod 755 "$SCRIPT_PATH"

echo
echo "✅ Pełne GUI zostało zainstalowane."\necho "ℹ️ Roblox Studio MCP działa na Windows; Termux nie instaluje SDK MCP, ponieważ jego zależność pydantic-core nie ma zgodnego gotowego pakietu Android."
echo "Uruchom: 321 CODE"
echo "Odinstalowanie: 321 uninstall"
echo
hash -r
trap - ERR
"$SCRIPT_PATH" CODE
