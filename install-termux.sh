#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
backup="$APP_HOME.backup"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
DATA_RUNTIME="$XDG_DATA_HOME/321Code/runtime/llama.cpp"
BIN_DIR="$PREFIX/bin"
WRAPPER="$BIN_DIR/321"
SOURCE_URL="https://codeload.github.com/kaielk09/321codeai/tar.gz/refs/heads/main"
BINARY_URL="https://github.com/kaielk09/321codeai/releases/download/termux-latest/321-code-ui-aarch64.tar.gz"

fail() {
  code=$?
  if [ -n "${backup:-}" ] && [ -d "$backup" ]; then
    rm -rf "$APP_HOME"
    mv "$backup" "$APP_HOME" || true
  fi
  echo
  echo "Instalacja 321 Code nie powiodła się. Przywrócono poprzednią wersję, jeśli była dostępna."
  exit "$code"
}
trap fail ERR

if [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator działa tylko w Termux."
  exit 1
fi

pkg update -y
pkg install -y python python-pip curl tar

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "Pobieranie pełnego projektu 321 Code AI..."
curl -fL --retry 3 --retry-delay 2 "$SOURCE_URL" -o "$tmp/source.tar.gz"
mkdir -p "$tmp/source"
tar -xzf "$tmp/source.tar.gz" -C "$tmp/source"
source_dir="$(find "$tmp/source" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
test -n "$source_dir"
test -s "$source_dir/backend_rpc.py"
test -s "$source_dir/api_client.py"

echo "Instalowanie usług backendu (bez uruchamiania interfejsu Python)..."
# Termux zarządza własnym pip. Nigdy nie aktualizuj tu pip.
python -m pip install --only-binary=:all: "textual>=1.0,<2.0"

echo "Pobieranie natywnego interfejsu C++ dla Android ARM64..."
curl -fL --retry 3 --retry-delay 2 "$BINARY_URL" -o "$tmp/321-code-ui.tar.gz"
mkdir -p "$tmp/native"
tar -xzf "$tmp/321-code-ui.tar.gz" -C "$tmp/native"
test -x "$tmp/native/321-code-ui"
test -x "$tmp/native/runtime/llama.cpp/llama-server" || {
  echo "Paczka nie zawiera llama-server ARM64. Stara instalacja nie zostanie naruszona."
  exit 1
}

echo "Instalowanie aplikacji..."
rm -rf "$backup"
if [ -d "$APP_HOME" ]; then mv "$APP_HOME" "$backup"; fi
mkdir -p "$(dirname "$APP_HOME")"
if ! mv "$source_dir" "$APP_HOME"; then
  rm -rf "$APP_HOME"
  [ ! -d "$backup" ] || mv "$backup" "$APP_HOME"
  exit 1
fi
install -m 755 "$tmp/native/321-code-ui" "$APP_HOME/321-code-ui"
mkdir -p "$DATA_RUNTIME"
install -m 755 "$tmp/native/runtime/llama.cpp/llama-server" "$DATA_RUNTIME/llama-server"

mkdir -p "$BIN_DIR"
cat > "$tmp/321" <<'WRAPPER'
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
APP_HOME="$HOME/.local/share/321code"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
ACTION="$(printf '%s' "$*" | awk '{print tolower($1)}')"
if [ "$ACTION" = "uninstall" ]; then
  rm -f "$PREFIX/bin/321"
  rm -rf "$APP_HOME"
  echo "321 Code odinstalowany. Pobrane modele poza folderem aplikacji pozostają bez zmian."
  exit 0
fi
if [ "$ACTION" = "--version" ] || [ "$ACTION" = "-v" ]; then
  echo "321 Code AI 2.1.0 (C++ / Termux ARM64)"
  exit 0
fi
if [ "$ACTION" = "mcp-install" ]; then
  python -m pip install "mcp>=1.2,<2"
  exit $?
fi
if [ "$ACTION" = "code" ]; then shift; fi
if [ ! -x "$APP_HOME/321-code-ui" ] || [ ! -f "$APP_HOME/backend_rpc.py" ]; then
  echo "Brak natywnego GUI lub backendu. Uruchom ponownie instalator."
  exit 1
fi
export 321_CODE_PYTHON="$(command -v python)"
exec "$APP_HOME/321-code-ui" "$@"
WRAPPER
install -m 755 "$tmp/321" "$WRAPPER"
rm -rf "$backup"
trap - ERR

echo
echo "Zainstalowano 321 Code AI — natywny interfejs C++ dla Termux."
echo "Uruchom: 321 code"
echo "Odinstaluj: 321 uninstall"
