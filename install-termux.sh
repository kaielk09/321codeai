#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

APP_HOME="$HOME/.local/share/321code"
BIN_DIR="${PREFIX:?Termux PREFIX is not set}/bin"
SCRIPT_PATH="$BIN_DIR/321"
RELEASE_URL="https://github.com/kaielk09/321codeai/releases/download/termux-latest/321-code-ui-aarch64.tar.gz"

fail() {
  echo
  echo "❌ Instalacja 321 Code nie powiodła się."
  echo "Sprawdź komunikat powyżej."
  exit 1
}
trap fail ERR

if [ -z "${TERMUX_VERSION:-}" ] && [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator działa tylko w Termux."
  exit 1
fi

if [ "$(uname -m)" != "aarch64" ]; then
  echo "Ten build jest przeznaczony dla Androida ARM64 (aarch64)."
  exit 1
fi

echo "321 CODE • instalacja gotowego builda C++ z GitHub Actions"
pkg update -y
pkg install -y curl tar

mkdir -p "$APP_HOME/bin" "$BIN_DIR"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "Pobieranie gotowego pliku wykonywalnego..."
curl -fL --retry 3 "$RELEASE_URL" -o "$tmp/321-code-ui.tar.gz"
tar -xzf "$tmp/321-code-ui.tar.gz" -C "$tmp"

if [ ! -x "$tmp/321-code-ui" ]; then
  echo "Archiwum nie zawiera pliku 321-code-ui."
  exit 1
fi

install -m 755 "$tmp/321-code-ui" "$APP_HOME/bin/321-code-ui"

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
exec "$APP_HOME/bin/321-code-ui"
WRAPPER
chmod 755 "$SCRIPT_PATH"
trap - ERR

echo
echo "✅ Pobrano i zainstalowano gotowy build C++."
echo "Na telefonie nie jest uruchamiany CMake ani kompilator."
echo "Uruchom: 321 CODE"
"$SCRIPT_PATH" CODE
