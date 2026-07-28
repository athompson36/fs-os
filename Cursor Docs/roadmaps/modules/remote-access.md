# Module Roadmap — Remote Access (WireGuard VPN)

| Field | Value |
|-------|-------|
| **ID** | `remote-access` |
| **Category** | FS-OS Core |
| **Maturity** | early |
| **Tech** | Python + WireGuard · Dashboard |
| **Audit date** | 2026-07-28 |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 55% | `█████░░░░░` |
| **Documentation** | 80% | `████████░░` |
| **FS-OS integration** | 70% | `███████░░░` |

## Done

- [x] WireGuard keygen + server/peer config generation
- [x] Easy setup API + dashboard Remote page
- [x] Companion invite + QR payload (`fsos.companion.invite/v1`)
- [x] Invite URI `fsos://pair?…`
- [x] Pair redeem + peer revoke
- [x] VPN off by default
- [x] Apply-hint commands for `wg-quick`

## Next

- [ ] Optional one-click `wg-quick` apply when running with privileges
- [ ] Companion iOS/Android app (scan QR / open invite)
- [ ] Push invite via email/SMS/AirDrop helpers
- [ ] Connection health / last-handshake display from `wg show`
- [ ] Split-tunnel presets (studio LAN only vs full tunnel)

## Related

- Workflow: [`Cursor Docs/workflows/remote-access-vpn.md`](../../workflows/remote-access-vpn.md)
- Code: `tools/remote-access/`
