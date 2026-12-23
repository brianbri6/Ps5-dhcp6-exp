# ps5-dhcp6-exp

Linux auto-jailbreak wrapper for [Gl0ttis/ps5-blu-point](https://github.com/Gl0ttis/ps5-blu-point) — DHCPv6 pre-auth RCE on PS5, hard-coded to **firmware 11.00** (relapse payload).

## One-line install

```bash
curl -fsSL https://raw.githubusercontent.com/brianbri6/Ps5-dhcp6-exp/main/install.sh | sudo bash
```

Installs to `/opt/ps5-dhcp6-exp` and drops `blu-point-11.00` in `/usr/local/bin`.

## Run

```bash
sudo blu-point-11.00
```

Pick the NIC connected to the PS5, then on the PS5:
**Settings → Network → Test Internet Connection**.

Lands in ~16 s. Retries up to 5 times.

## PS5 wiring (one-time)

Direct Ethernet cable to the Linux box, or same switch with no router in between. On the PS5:

```
Settings → Network → Set Up Internet Connection → Use a LAN Cable → Custom
    IP address:  10.77.0.2
    Mask:        255.255.255.0
    Gateway:     10.77.0.1
    DNS:         10.77.0.1   (any value)
    MTU:         Automatic
    Proxy:       Do Not Use
```

## What's here

| Path | Purpose |
|---|---|
| `install.sh` | One-line installer. |
| `auto_jailbreak.py` | Orchestrator (adapter pick, IP setup, retries). |
| `blu-point-11.00.sh` | Script launcher (uses system python3 + bundled `src/`). |
| `setup.sh` | Manual dependency installer (apt). |
| `build_binary.sh` | Rebuild `dist/blu-point-11.00` from source. |
| `auto_jailbreak_linux.spec` | PyInstaller spec. |
| `dist/blu-point-11.00` | Prebuilt single-file binary (x86_64, glibc 2.35+). |
| `src/` | Full upstream `ps5-blu-point` source. |

## Firewall

Allow DHCPv6 (UDP 546/547), ICMPv6, and outbound TCP 9020 on the PS5-facing NIC. Easiest first test:

```bash
sudo ufw disable
```

## Notes

- Firmware 11.00 is in the upstream "expected vulnerable, untested" range (3.00–13.60), but the **11.00 offsets are already in `src/offsets.py`** and 11.40 is hardware-confirmed, so it should work.
- Jailbreak wipes on power cycle, same as any userland chain — just re-run.
- Payload is etaHEN-compatible (`relapse → kexp → elfldr`).

## Credits

- Upstream exploit chain: [Gl0ttis/ps5-blu-point](https://github.com/Gl0ttis/ps5-blu-point)
- Kernel exploit (relapse/AIO UAF) and [wobkot](https://github.com/ufm42/wobkot) by ufm42
- [kexp](https://github.com/ufm42/kexp) by ufm42
- [elfldr](https://github.com/ps5-payload-dev/elfldr) by ps5-payload-dev
