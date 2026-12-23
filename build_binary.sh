#!/usr/bin/env bash
# Rebuild the single-file binary from source.
# You normally don't need this — dist/blu-point-11.00 is already prebuilt.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

if ! command -v pyinstaller >/dev/null; then
    echo "[*] Installing PyInstaller..."
    pip3 install --user --upgrade pyinstaller scapy platformdirs || \
        pip3 install --break-system-packages --upgrade pyinstaller scapy platformdirs
fi

rm -rf build dist
pyinstaller --clean --noconfirm auto_jailbreak_linux.spec
echo
echo "[+] Built: $HERE/dist/blu-point-11.00"
echo "    Run: sudo ./dist/blu-point-11.00"
