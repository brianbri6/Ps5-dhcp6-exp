#!/usr/bin/env python3
"""
PS5 Blu-Point auto-jailbreak launcher for Linux (firmware 11.00).

Wraps Gl0ttis/ps5-blu-point in a TUI that:
  - picks an Ethernet interface
  - sets 10.77.0.1/24 on it (via `ip addr add`)
  - waits for the PS5 at 10.77.0.2
  - runs the full exploit chain (relapse payload, firmware 11.00)
  - retries on failure
"""
import os
import sys
import subprocess
import time
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
if getattr(sys, 'frozen', False):
    SRC_DIR = os.path.join(sys._MEIPASS, 'src')
else:
    SRC_DIR = os.path.join(HERE, 'src')

FIRMWARE = '11.00'
PS5_IP = '10.77.0.2'
HOST_IP = '10.77.0.1'
MAX_ATTEMPTS = 5


def banner():
    print('=' * 64)
    print('  PS5 Blu-Point auto-jailbreak | Linux | firmware 11.00')
    print('=' * 64)


def is_root():
    return os.geteuid() == 0


def check_deps():
    try:
        import scapy  # noqa: F401
    except ImportError:
        print('[-] python3-scapy not installed. Run ./setup.sh first,')
        print('    or: sudo apt install python3-scapy')
        sys.exit(1)


def list_adapters():
    """Return list of (name, state, is_wifi) tuples via `ip -o link show`."""
    try:
        out = subprocess.check_output(['ip', '-o', 'link', 'show'], text=True,
                                      timeout=5)
    except Exception as e:
        print(f'[-] Could not list adapters: {e}')
        return []
    adapters = []
    for line in out.splitlines():
        # "2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> ..."
        parts = line.split(':', 2)
        if len(parts) < 3:
            continue
        name = parts[1].strip().split('@')[0]
        if name == 'lo':
            continue
        flags = parts[2]
        state = 'UP' if 'state UP' in flags or ',UP,' in flags else 'DOWN'
        # crude wifi detect
        is_wifi = os.path.exists(f'/sys/class/net/{name}/wireless')
        adapters.append((name, state, is_wifi))
    return adapters


def pick_adapter(auto_name=None):
    adapters = list_adapters()
    if not adapters:
        return None
    if auto_name:
        for name, _, _ in adapters:
            if auto_name == name or auto_name.lower() in name.lower():
                return name
    # Prefer wired UP interfaces
    adapters.sort(key=lambda a: (a[2], a[1] != 'UP', a[0]))
    print()
    print('Available network interfaces:')
    for i, (name, state, wifi) in enumerate(adapters, 1):
        tag = 'wifi' if wifi else 'wired'
        print(f'  {i:2d}) [{state:4}] {name:20} ({tag})')
    print()
    while True:
        choice = input('Pick the interface connected to the PS5 (number): ').strip()
        if choice.isdigit() and 1 <= int(choice) <= len(adapters):
            return adapters[int(choice) - 1][0]


def ensure_host_ip(iface):
    """Make sure iface has 10.77.0.1/24 and is up."""
    try:
        out = subprocess.check_output(['ip', '-o', '-4', 'addr', 'show', iface],
                                      text=True)
    except subprocess.CalledProcessError:
        out = ''
    if f'{HOST_IP}/24' in out:
        print(f'[+] Host IP {HOST_IP}/24 already set on {iface}.')
    else:
        print(f'[*] Adding {HOST_IP}/24 to {iface}...')
        r = subprocess.run(['ip', 'addr', 'add', f'{HOST_IP}/24', 'dev', iface],
                           capture_output=True, text=True)
        if r.returncode != 0 and 'File exists' not in (r.stderr or ''):
            print(f'[!] ip addr add failed: {r.stderr.strip()}')
            return False
    subprocess.run(['ip', 'link', 'set', iface, 'up'], check=False)
    return True


def ping_ps5(timeout_s=30):
    print(f'[*] Waiting for PS5 at {PS5_IP} (up to {timeout_s}s)...')
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        r = subprocess.run(['ping', '-c', '1', '-W', '1', PS5_IP],
                           capture_output=True, text=True)
        if r.returncode == 0:
            print(f'[+] PS5 reachable at {PS5_IP}.')
            return True
        time.sleep(1)
    print(f'[-] PS5 did not respond on {PS5_IP}.')
    return False


def run_exploit(iface):
    exploit_py = os.path.join(SRC_DIR, 'exploit.py')
    cmd = [sys.executable, exploit_py,
           '--iface', iface,
           '--firmware', FIRMWARE,
           '--target-ip', PS5_IP,
           '--payload', 'relapse']
    print('[*] Launching exploit:')
    print('    ' + ' '.join(cmd))
    print()
    env = os.environ.copy()
    env['PYTHONPATH'] = SRC_DIR + os.pathsep + env.get('PYTHONPATH', '')
    return subprocess.call(cmd, cwd=SRC_DIR, env=env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--iface', help='interface name (skips the menu)')
    ap.add_argument('--skip-ip-setup', action='store_true')
    ap.add_argument('--skip-ping', action='store_true')
    ap.add_argument('--attempts', type=int, default=MAX_ATTEMPTS)
    args = ap.parse_args()

    banner()

    if not is_root():
        print('[-] Must run as root (raw-socket access).')
        print('    Re-run with: sudo ./blu-point-11.00.sh')
        sys.exit(1)

    check_deps()

    iface = pick_adapter(args.iface)
    if not iface:
        print('[-] No usable interface.')
        sys.exit(1)
    print(f'[+] Using interface {iface}.')

    if not args.skip_ip_setup:
        ensure_host_ip(iface)

    print()
    print('━' * 64)
    print(' Set up the PS5 (do this once, then leave it):')
    print('  Settings → Network → Set Up Internet Connection → Use a LAN Cable')
    print('  → Custom → Manual IP:')
    print(f'    IP:       {PS5_IP}')
    print('    Mask:     255.255.255.0')
    print(f'    Gateway:  {HOST_IP}')
    print(f'    DNS:      {HOST_IP}  (any value works)')
    print('  → MTU: Automatic → Proxy: Do Not Use → Save')
    print('━' * 64)
    print()

    if not args.skip_ping:
        if not ping_ps5(60):
            print('    Continuing anyway — ping can fail even when the PS5 is up.')

    for attempt in range(1, args.attempts + 1):
        print()
        print(f'=== Jailbreak attempt {attempt}/{args.attempts} ===')
        print('>>> On the PS5: Settings → Network → Test Internet Connection <<<')
        print()
        rc = run_exploit(iface)
        if rc == 0:
            print()
            print('=' * 64)
            print('  Success. The jailbreak payload has been delivered.')
            print('=' * 64)
            return 0
        print(f'[-] Exploit returned {rc}. Retrying in 3s...')
        time.sleep(3)

    print()
    print('[-] All attempts failed. Common checks:')
    print('    - PS5 and host on the same L2 segment (direct cable or same switch)')
    print('    - IPv6 enabled on the host NIC (Blu-Point is DHCPv6)')
    print('    - Host firewall (ufw/nftables) not dropping DHCPv6/ICMPv6')
    print('    - PS5 firmware is really 11.00 (Settings → System → System Software)')
    return 1


if __name__ == '__main__':
    sys.exit(main())
