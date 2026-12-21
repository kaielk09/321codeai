#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
if ! command -v python >/dev/null 2>&1 || [ ! -f "$APP_HOME/main.py" ]; then
  echo "Brak pełnej aplikacji 321 Code. Uruchom instalator: bash install-termux.sh"
  exit 1
fi
exec python "$APP_HOME/main.py" CODE --tui "$@"
