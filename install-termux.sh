#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

APP_HOME="$HOME/.local/share/321code"
BIN_DIR="${PREFIX:?Termux PREFIX is not set}/bin"
WRAPPER="$BIN_DIR/321"
ASSET_URL="https://github.com/kaielk09/321codeai/releases/download/termux-latest/321-code-ui-aarch64.tar.gz"

fail() {
  echo
  echo "Instalacja 321 Code nie powiodła się. Poprzednia instalacja została zachowana."
  exit 1
}
trap fail ERR

if [ ! -d "/data/data/com.termux/files/usr" ]; then
  echo "Ten instalator działa tylko w Termux."
  exit 1
fi

case "$(uname -m)" in
  aarch64|arm64) ;;
  *) echo "Ta kompilacja wymaga Android ARM64 (aarch64)."; exit 1 ;;
esac

pkg update -y
pkg install -y curl tar

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "Pobieranie gotowej aplikacji C++ z GitHub Releases..."
curl -fL --retry 3 --retry-delay 2 "$ASSET_URL" -o "$tmp/321-code-ui.tar.gz"
tar -tzf "$tmp/321-code-ui.tar.gz" | grep -qx "321-code-ui"
mkdir -p "$tmp/unpacked"
tar -xzf "$tmp/321-code-ui.tar.gz" -C "$tmp/unpacked"
test -s "$tmp/unpacked/321-code-ui"
chmod 755 "$tmp/unpacked/321-code-ui"

mkdir -p "$(dirname "$APP_HOME")" "$BIN_DIR"
backup="$APP_HOME.backup"
rm -rf "$backup"
if [ -d "$APP_HOME" ]; then mv "$APP_HOME" "$backup"; fi
mkdir -p "$APP_HOME"
if ! install -m 755 "$tmp/unpacked/321-code-ui" "$APP_HOME/321-code-ui"; then
  rm -rf "$APP_HOME"
  [ ! -d "$backup" ] || mv "$backup" "$APP_HOME"
  exit 1
fi

cat > "$tmp/321" <<'WRAPPER'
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
  echo "321 Code AI C++ (Termux ARM64)"
  exit 0
fi
if [ "$ACTION" = "code" ]; then shift; fi
if [ ! -x "$APP_HOME/321-code-ui" ]; then
  echo "Nie znaleziono programu. Uruchom ponownie instalator."
  exit 1
fi
exec "$APP_HOME/321-code-ui" "$@"
WRAPPER
install -m 755 "$tmp/321" "$WRAPPER"
rm -rf "$backup"
trap - ERR

echo
echo "321 Code C++ został zainstalowany."
echo "Uruchom poleceniem: 321 code"
echo "Odinstaluj poleceniem: 321 uninstall"
