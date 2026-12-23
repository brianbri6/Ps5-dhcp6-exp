#!/usr/bin/env bash
# One-line installer for ps5-dhcp6-exp (Blu-Point auto-jailbreak, fw 11.00)
#   curl -fsSL https://raw.githubusercontent.com/brianbri6/Ps5-dhcp6-exp/main/install.sh | sudo bash
#
# Fetches the repo to /opt/ps5-dhcp6-exp, installs deps, and drops a
# `blu-point-11.00` command in /usr/local/bin so you can run it from anywhere.

set -e

REPO_URL="${REPO_URL:-https://github.com/brianbri6/Ps5-dhcp6-exp}"
DEST="${DEST:-/opt/ps5-dhcp6-exp}"
BIN_LINK="/usr/local/bin/blu-point-11.00"

# --- Self-elevate to root ---
if [[ $EUID -ne 0 ]]; then
    exec sudo -E bash "$0" "$@"
fi

echo "============================================================"
echo "  ps5-dhcp6-exp installer | Blu-Point auto-jailbreak (fw 11.00)"
echo "============================================================"

# --- Dependencies ---
echo "[*] Installing dependencies (apt)..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3 python3-scapy iproute2 iputils-ping git ca-certificates

# --- Fetch repo ---
if [[ -d "$DEST/.git" ]]; then
    echo "[*] Updating existing checkout at $DEST..."
    git -C "$DEST" fetch --depth 1 origin main
    git -C "$DEST" reset --hard origin/main
else
    echo "[*] Cloning into $DEST..."
    rm -rf "$DEST"
    git clone --depth 1 "$REPO_URL" "$DEST"
fi

# --- Permissions ---
chmod +x "$DEST"/*.sh 2>/dev/null || true
if [[ -f "$DEST/dist/blu-point-11.00" ]]; then
    chmod +x "$DEST/dist/blu-point-11.00"
fi

# --- Symlink ---
if [[ -f "$DEST/dist/blu-point-11.00" ]]; then
    ln -sf "$DEST/dist/blu-point-11.00" "$BIN_LINK"
    LAUNCH_NOTE="prebuilt binary"
else
    ln -sf "$DEST/blu-point-11.00.sh" "$BIN_LINK"
    LAUNCH_NOTE="script launcher (bundled source)"
fi

echo
echo "[+] Installed to $DEST ($LAUNCH_NOTE)"
echo
echo "    Wire PS5 to this machine via Ethernet (same switch or direct cable)."
echo "    On the PS5: Settings → Network → Set Up Internet Connection → Manual IP:"
echo "       IP 10.77.0.2  mask 255.255.255.0  gw 10.77.0.1  DNS 10.77.0.1"
echo
echo "    Then run:"
echo "       sudo blu-point-11.00"
echo
echo "    Or directly:"
echo "       sudo $DEST/dist/blu-point-11.00"
echo
