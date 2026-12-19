#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_HOME="$HOME/.local/share/321code"
BIN_DIR="$PREFIX/bin"
if [ -z "${TERMUX_VERSION:-}" ] && [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator jest przeznaczony dla Termux na Androidzie."
  exit 1
fi
echo
echo "321 CODE • INSTALATOR TERMUX"
pkg update -y
pkg install -y python
mkdir -p "$APP_HOME" "$BIN_DIR"
cp -a "$ROOT/." "$APP_HOME/"
cd "$APP_HOME"
if [ ! -d ".venv" ]; then
  python -m venv .venv
fi
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m py_compile main.py mcp_integration.py
cat > "$BIN_DIR/321" <<'WRAPPER'
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
APP_HOME="$HOME/.local/share/321code"
SELF="$PREFIX/bin/321"
ACTION="${1:-}"
if [ "${ACTION,,}" = "UNINSTALL" ]; then
  rm -f "$SELF"
  rm -rf "$APP_HOME" "$HOME/321Code"
  echo "321 Code został odinstalowany."
  exit 0
fi
if [ "${ACTION,,}" != "CODE" ]; then
  echo "Użycie: 321 code"
  echo "Odinstalowanie: 321 uninstall"
  exit 2
fi
shift
cd "$APP_HOME"
exec "$APP_HOME/.venv/bin/python" main.py "$@"
WRAPPER
chmod +x "$BIN_DIR/321"
echo
echo "Instalacja zakończona!"
echo "Uruchom: 321 code"
echo "Odinstaluj: 321 uninstall"
echo "Aplikacja nie została uruchomiona automatycznie."
