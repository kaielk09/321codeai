#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [ -z "${TERMUX_VERSION:-}" ] && [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator jest przeznaczony dla Termux na Androidzie."
  exit 1
fi

echo
echo "321 CODE • INSTALATOR TERMUX"
echo "Instaluję wymagane pakiety..."
pkg update -y
pkg install -y python git

if [ ! -d ".venv" ]; then
  python -m venv .venv
fi

python -m py_compile main.py mcp_integration.py

echo "Instaluję zależności 321 Code..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo
echo "Instalacja zakończona."
echo "Uruchamiam 321 Code..."
exec .venv/bin/python main.py "$@"
