#!/usr/bin/env bash
# Blu-Point auto-jailbreak launcher (Ubuntu, firmware 11.00).
# Re-executes under sudo if not root, then runs the Python orchestrator.

set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

if [[ $EUID -ne 0 ]]; then
    exec sudo -E "$0" "$@"
fi

# Prefer python3 from PATH
PY="$(command -v python3 || true)"
if [[ -z "$PY" ]]; then
    echo "[-] python3 not found. Run ./setup.sh first."
    exit 1
fi

if ! "$PY" -c "import scapy" >/dev/null 2>&1; then
    echo "[-] python3-scapy missing. Run ./setup.sh first."
    exit 1
fi

exec "$PY" "$HERE/auto_jailbreak.py" "$@"
