# Module Roadmap — Studio Service

| Field | Value |
|-------|-------|
| **ID** | `studio-service` |
| **Category** | FS-OS Core |
| **Maturity** | early |
| **Tech** | Python + SQLite · Dashboard |
| **Audit date** | 2026-07-28 |
| **Upstream** | [athompson36/service-department](https://github.com/athompson36/service-department) |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 60% | `██████░░░░` |
| **Documentation** | 85% | `████████░░` |
| **FS-OS integration** | 70% | `███████░░░` |

## Done

- [x] Domain map (electrical → studio entities)
- [x] SQLite store: clients, sessions, rooms, inventory, quotes, invoices, payments, time, compliance, communications
- [x] Approve-before-send gates for quotes, invoices, communications
- [x] Dashboard **Studio Ops** page + `/api/studio-service/*`
- [x] Module status + roadmap + tests

## Next

- [ ] Purchase orders / vendor payouts UI
- [ ] Room + engineer calendar / conflict detection
- [ ] CSV / PDF export for CPA
- [ ] Client / team portal via Remote Access companion
- [ ] Link Sessions ↔ `Projects/` song contexts
- [ ] Voice capture → session notes (when Live Conversation enabled)

## Related

- Context: [`Cursor Docs/context/studio-service-department-context.md`](../../context/studio-service-department-context.md)
- Workflow: [`Cursor Docs/workflows/studio-service-ops.md`](../../workflows/studio-service-ops.md)
- Code: `tools/studio-service/`
