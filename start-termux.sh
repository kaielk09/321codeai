#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
if ! command -v python >/dev/null 2>&1 || [ ! -x "$APP_HOME/321-code-ui" ] || [ ! -f "$APP_HOME/backend_rpc.py" ]; then
  echo "Brak natywnej aplikacji 321 Code. Uruchom instalator: bash install-termux.sh"
  exit 1
fi
exec env "321_CODE_PYTHON=$(command -v python)" "$APP_HOME/321-code-ui" "$@"
