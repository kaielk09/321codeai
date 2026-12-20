#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

APP_HOME="$HOME/.local/share/321code"
BIN_DIR="${PREFIX:?Termux PREFIX is not set}/bin"
WRAPPER="$BIN_DIR/321"
REPO_ARCHIVE="https://codeload.github.com/kaielk09/321codeai/tar.gz/refs/heads/main"

fail() {
  echo
  echo "❌ Instalacja 321 Code nie powiodła się."
  echo "Nie usunięto poprzedniej instalacji."
  exit 1
}
trap fail ERR

if [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator działa tylko w Termux."
  exit 1
fi

echo "321 CODE • instalacja aplikacji Python z GitHub"
pkg update -y
pkg install -y python curl tar

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "Pobieranie kodu 321 Code..."
curl -fL --retry 3 "$REPO_ARCHIVE" -o "$tmp/321code.tar.gz"
mkdir -p "$tmp/source"
tar -xzf "$tmp/321code.tar.gz" --strip-components=1 -C "$tmp/source"

required_files=(
  "main.py"
  "termux_main.py"
  "termux_mode.py"
  "api_client.py"
  "api_catalog.py"
  "api_catalog.json"
  "requirements.txt"
)
for file in "${required_files[@]}"; do
  if [ ! -s "$tmp/source/$file" ]; then
    echo "Brakuje pliku w repozytorium: $file"
    exit 1
  fi
done

echo "Przygotowywanie prywatnego środowiska Python..."
python -m venv "$tmp/source/.venv"
"$tmp/source/.venv/bin/python" -m pip install --disable-pip-version-check --upgrade pip
"$tmp/source/.venv/bin/python" -m pip install --disable-pip-version-check -r "$tmp/source/requirements.txt"

echo "Instalowanie plików..."
mkdir -p "$(dirname "$APP_HOME")" "$BIN_DIR"
old_home="$APP_HOME.old"
rm -rf "$old_home"
if [ -d "$APP_HOME" ]; then
  mv "$APP_HOME" "$old_home"
fi
if ! mv "$tmp/source" "$APP_HOME"; then
  [ ! -d "$old_home" ] || mv "$old_home" "$APP_HOME"
  exit 1
fi
rm -rf "$old_home"

cat > "$WRAPPER" <<'WRAPPER_SCRIPT'
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
ACTION="$(printf '%s' "${1:-}" | tr '[:upper:]' '[:lower:]')"

if [ "$ACTION" = "uninstall" ]; then
  rm -f "${PREFIX:?}/bin/321"
  rm -rf "$APP_HOME"
  echo "321 Code odinstalowany."
  exit 0
fi

if [ "$ACTION" = "--version" ] || [ "$ACTION" = "-v" ]; then
  echo "321 Code AI — wersja z GitHub main"
  exit 0
fi

if [ "$ACTION" = "code" ]; then
  shift
fi

if [ ! -x "$APP_HOME/.venv/bin/python" ]; then
  echo "Nie znaleziono środowiska 321 Code. Uruchom ponownie instalator."
  exit 1
fi

export PYTHONUTF8=1
export PYTHONPATH="$APP_HOME${PYTHONPATH:+:$PYTHONPATH}"
exec "$APP_HOME/.venv/bin/python" "$APP_HOME/main.py" "$@"
WRAPPER_SCRIPT
chmod 755 "$WRAPPER"

trap - ERR
echo
echo "✅ 321 Code zainstalowany."
echo "Uruchamianie interfejsu..."
"$WRAPPER" CODE
