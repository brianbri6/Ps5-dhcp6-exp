#!/usr/bin/env bash
# One-time dependency installer for Ubuntu/Debian.

set -e
if [[ $EUID -ne 0 ]]; then
    exec sudo -E "$0" "$@"
fi

echo "============================================================="
echo "  Blu-Point setup | installing dependencies"
echo "============================================================="

apt-get update
apt-get install -y python3 python3-scapy iproute2 iputils-ping

echo
echo "[+] Setup complete."
echo "    Run: sudo ./blu-point-11.00.sh"
