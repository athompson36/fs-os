# Remote Access — WireGuard VPN for Flyover Studio OS

Built-in **open-source VPN** (WireGuard) with easy dashboard setup and companion phone pairing via **QR code** or **invite**.

**Off by default.**

## Quick start

```bash
pip install -r tools/remote-access/requirements.txt
# Dashboard → Remote → Easy Setup → Create Invite + QR
```

## Package

- `remote_access.py` — `RemoteAccessManager` (setup, invites, configs)
- State: `Cursor Docs/config/remote-access.json`
- Server conf: `Cursor Docs/config/wireguard/fsos0.conf`

## Tests

```bash
cd tools/remote-access && python3 -m pytest tests/ -v --import-mode=importlib
```
