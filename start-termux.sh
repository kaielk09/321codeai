#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_HOME="$HOME/.local/share/321code"
if [ -f "$APP_HOME/termux_main.py" ]; then
  TARGET="$APP_HOME/termux_main.py"
elif [ -f "$ROOT/termux_main.py" ]; then
  TARGET="$ROOT/termux_main.py"
else
  echo "Brak 321 Code. Uruchom: bash install-termux.sh"
  exit 1
fi
exec python "$TARGET" "$@"
