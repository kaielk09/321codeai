#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [ ! -x ".venv/bin/python" ]; then
  echo "Brak środowiska Python. Uruchom najpierw: bash install-termux.sh"
  exit 1
fi

exec .venv/bin/python main.py "$@"
