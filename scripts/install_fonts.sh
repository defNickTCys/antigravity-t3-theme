#!/usr/bin/env bash
# Install official Google Sans Flex & Google Sans Code (SIL OFL 1.1) for the current Linux user.
set -euo pipefail

FORCE="${1:-}"
FONTS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/google-sans"
mkdir -p "$FONTS_DIR"

FONTS_COMMIT="38f49ace70adb7c6cfa5953562eba3fd59a01cb7"

verify_sha256() {
  local file="$1"
  local expected="$2"
  local actual=""
  if command -v sha256sum >/dev/null 2>&1; then
    actual="$(sha256sum "$file" | awk '{print $1}')"
  elif command -v shasum >/dev/null 2>&1; then
    actual="$(shasum -a 256 "$file" | awk '{print $1}')"
  else
    echo "error: sha256sum or shasum is required to verify font integrity" >&2
    return 1
  fi
  if [[ "$actual" != "$expected" ]]; then
    echo "error: SHA-256 mismatch for $file (expected $expected, got $actual)" >&2
    return 1
  fi
}

download_font() {
  local file="$1"
  local url="$2"
  local sha256="$3"
  local dest="$FONTS_DIR/$file"
  if [[ -f "$dest" && "$FORCE" != "--force" ]]; then
    echo "Already present: $file"
    return 0
  fi
  echo "Downloading $file..."
  local tmp
  tmp="$(mktemp "$FONTS_DIR/.${file}.XXXXXX.tmp")"
  trap 'rm -f "$tmp"' RETURN
  curl -fsSL "$url" -o "$tmp"
  verify_sha256 "$tmp" "$sha256"
  mv -f "$tmp" "$dest"
  trap - RETURN
}

download_font "GoogleSansFlex.ttf" \
  "https://raw.githubusercontent.com/google/fonts/${FONTS_COMMIT}/ofl/googlesansflex/GoogleSansFlex%5BROND%2Copsz%2Cslnt%2Cwdth%2Cwght%5D.ttf" \
  "a9ac770798857d5e8ac593ced42b22e40a7c08cec98319f92b0eccc2783a77ba"
download_font "GoogleSansCode.ttf" \
  "https://raw.githubusercontent.com/google/fonts/${FONTS_COMMIT}/ofl/googlesanscode/GoogleSansCode%5Bwght%5D.ttf" \
  "c9649573afcd966f61096b1e9c3c3115e7b54315ca2adf9839c6f8b17d5f8e1f"
download_font "GoogleSansCode-Italic.ttf" \
  "https://raw.githubusercontent.com/google/fonts/${FONTS_COMMIT}/ofl/googlesanscode/GoogleSansCode-Italic%5Bwght%5D.ttf" \
  "bdf116292f27aca16e2aefb5534042a25f244d3a9187a521ce97fc2117a4a844"

if command -v fc-cache >/dev/null 2>&1; then
  fc-cache -f "$FONTS_DIR"
fi

cat <<'EOF'

Installed Google Sans Flex & Google Sans Code (OFL 1.1) into ~/.local/share/fonts/google-sans.
In T3 Code -> Settings -> Appearance -> Typography:
  - Interface font: Google Sans Flex
  - Code font:      Google Sans Code
Restart T3 Code if the new font families do not appear immediately.
EOF
