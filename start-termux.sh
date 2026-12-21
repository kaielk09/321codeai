#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
if [ ! -x "$APP_HOME/.venv/bin/python" ] || [ ! -f "$APP_HOME/main.py" ]; then
  echo "Brak pełnej aplikacji 321 Code. Uruchom instalator: bash install-termux.sh"
  exit 1
fi
exec "$APP_HOME/.venv/bin/python" "$APP_HOME/main.py" CODE --tui "$@"
