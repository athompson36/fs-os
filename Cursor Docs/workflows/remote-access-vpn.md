# Remote Access — WireGuard VPN + Companion Pairing

## Overview

FS-OS includes a **built-in open-source VPN option** based on [WireGuard](https://www.wireguard.com/). It is **off by default**. Easy setup from the dashboard generates server keys and configs. The eventual companion phone app pairs by **scanning a QR code** shown on the OS computer, or by **accepting an invite** created in FS-OS.

## Easy setup (dashboard)

1. Open **Remote** in the sidebar (`/#remote`).
2. Enter **Studio Name** and optional **Public Endpoint** (DNS or public IP).
3. Click **Easy Setup** — generates WireGuard keys + `fsos0.conf` (VPN stays off).
4. Toggle **VPN Enabled** when ready.
5. Click **Show Apply Commands** and run `wg-quick` on the host (requires WireGuard tools + privileges).
6. Click **Create Invite + QR** for a phone — scan with the companion app.

Port-forward **UDP 51820** (or your listen port) if pairing from outside the LAN.

## Install WireGuard tools (host)

```bash
# macOS
brew install wireguard-tools

# Debian / Ubuntu
sudo apt install wireguard wireguard-tools
```

Then apply the generated config (path shown in Apply Commands):

```bash
sudo wg-quick up 'Cursor Docs/config/wireguard/fsos0.conf'
sudo wg show
```

## Companion pairing flows

### A — QR on the OS computer (preferred)

1. FS-OS → Remote → **Create Invite + QR**
2. Phone companion app → **Scan QR**
3. App installs WireGuard peer config + stores API base URL + invite token
4. App calls `POST /api/remote/pair` with the token to complete pairing

### B — Invite initiated from FS-OS

1. Create invite as above
2. Share `fsos://pair?token=…&invite=…` (AirDrop, message, etc.)
3. Companion opens the URI and completes the same pair step

### C — Stock WireGuard app (no companion yet)

1. Expand **WireGuard config / invite URI** under the QR
2. Import the config text into the official WireGuard iOS/Android app
3. Connect VPN — then use companion or browser to `http://10.44.0.1:5050`

## Invite payload schema

QR payload is JSON (`fsos.companion.invite/v1`):

```json
{
  "schema": "fsos.companion.invite/v1",
  "studio_name": "Flyover Studio",
  "invite_id": "…",
  "invite_token": "…",
  "expires_at": "2026-07-31T00:00:00Z",
  "vpn": {
    "type": "wireguard",
    "config": "[Interface]\n…",
    "endpoint": "vpn.example.com:51820",
    "address": "10.44.0.2/32"
  },
  "api": {
    "base_url": "http://10.44.0.1:5050",
    "pair_path": "/api/remote/pair",
    "invite_token": "…"
  }
}
```

URI form: `fsos://pair?token=<token>&invite=<invite_id>`

## API

| Endpoint | Purpose |
|----------|---------|
| `GET /api/remote/status` | VPN + peers + invites |
| `POST /api/remote/setup` | Easy setup |
| `POST /api/remote/enable` | `{enabled: bool}` |
| `POST /api/remote/settings` | Update name / endpoint / port |
| `POST /api/remote/invite` | Create peer + invite + QR payload |
| `GET /api/remote/invite/<id>` | Refresh QR payload |
| `POST /api/remote/pair` | Companion redeems token |
| `POST /api/remote/peer/<id>/revoke` | Revoke device |
| `GET /api/remote/apply-hint` | Host `wg-quick` commands |

## Files

| Path | Role |
|------|------|
| `tools/remote-access/remote_access.py` | Core manager |
| `Cursor Docs/config/remote-access.json` | State (enabled, peers, invites) |
| `Cursor Docs/config/wireguard/fsos0.conf` | Generated server config |
| `dashboard/` Remote page | UI |

## Security notes

- VPN **off by default** — enable deliberately
- Invite tokens expire (default 72h) and are single-use on redeem
- Revoke peers anytime from the dashboard
- Private keys live under `Cursor Docs/config/` — keep the repo private; do not commit real production keys to public remotes
- Prefer a dedicated DNS name + firewall allowlist for UDP listen port

## Companion app (future)

Minimum capabilities:

1. Scan QR / open `fsos://` invite
2. Install WireGuard tunnel from payload
3. Call `/api/remote/pair`
4. Talk to FS-OS API over the VPN (`10.44.0.1:5050`)

Roadmap module: `Cursor Docs/roadmaps/modules/remote-access.md`
