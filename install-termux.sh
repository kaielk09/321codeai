#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

APP_HOME="$HOME/.local/share/321code"
BIN_DIR="${PREFIX:?Termux PREFIX is not set}/bin"
SCRIPT_PATH="$BIN_DIR/321"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

fail() {
  echo
  echo "❌ Instalacja 321 Code nie powiodła się."
  echo "Sprawdź błąd powyżej i uruchom instalator ponownie."
  exit 1
}
trap fail ERR

if [ -z "${TERMUX_VERSION:-}" ] && [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator działa tylko w Termux."
  exit 1
fi

echo "321 CODE • instalacja C++ UI"
pkg update -y
pkg install -y git clang cmake make python python-pip

mkdir -p "$APP_HOME" "$BIN_DIR" "$APP_HOME/source"
cp -R "$ROOT/cpp-ui" "$APP_HOME/source/cpp-ui"
for file in main.py api_client.py api_catalog.py api_catalog.json mcp_integration.py; do
  [ -f "$ROOT/$file" ] && cp "$ROOT/$file" "$APP_HOME/source/$file"
done

echo "Przygotowanie backendu Python..."
python -m venv "$APP_HOME/.venv"
"$APP_HOME/.venv/bin/python" -m pip install --upgrade pip
"$APP_HOME/.venv/bin/python" -m pip install "textual>=1.0,<2.0"

echo "Budowanie interfejsu C++ (pierwsze budowanie pobiera FTXUI)..."
cmake -S "$APP_HOME/source/cpp-ui" -B "$APP_HOME/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$APP_HOME/build" --config Release -j "$(nproc)"

cat > "$SCRIPT_PATH" <<'WRAPPER'
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
ACTION="${1:-}"
ACTION="$(printf '%s' "$ACTION" | tr '[:upper:]' '[:lower:]')"
if [ "$ACTION" = "uninstall" ]; then
  rm -f "${PREFIX:?}/bin/321"
  rm -rf "$APP_HOME"
  echo "321 Code odinstalowany."
  exit 0
fi
if [ "$ACTION" != "code" ]; then
  echo "Użycie: 321 CODE | 321 uninstall"
  exit 2
fi
exec "$APP_HOME/build/321-code-ui"
WRAPPER
chmod 755 "$SCRIPT_PATH"
trap - ERR

echo
echo "✅ Zbudowano i zainstalowano C++ UI."
echo "Uruchom: 321 CODE"
echo "Uwaga: C++ UI jest jeszcze szkieletem; integracja czatu i konfiguracji z backendem Python nie jest ukończona."
"$SCRIPT_PATH" CODE
