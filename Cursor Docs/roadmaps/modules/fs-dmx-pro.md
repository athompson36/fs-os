# Module Roadmap — FS-DMX-Pro

| Field | Value |
|-------|-------|
| **ID** | `fs-dmx-pro` |
| **Category** | Lighting & Visual |
| **Maturity** | early |
| **Tech** | Python/Flask/Docker · RockPro64 |
| **Audit date** | 2026-07-28 |
| **Source roadmap** | `DEVELOPMENT_ROADMAP.md` |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 22% | `██░░░░░░░░` |
| **Documentation** | 48% | `█████░░░░░` |
| **FS-OS integration** | 28% | `███░░░░░░░` |

**Docs status:** stale · **Context:** missing · **Tests:** minimal

## Key Gaps

- No frontend
- AI/audio stubs
- No real DMX write path
- Progress docs contradict

## FS-OS Integration TODO

1. Wire dashboard Modules meter (done — this page).
2. Expose control surface (REST / MIDI / OSC / plugin) as appropriate for `Python/Flask/Docker · RockPro64`.
3. Refresh source docs/context if status is stale or missing.
4. Close hardware/field validation gaps before marking integration ≥ 80%.

## Related

- Full audit: [`Cursor Docs/audits/external-projects/full-audit-2026-07-28.md`](../../audits/external-projects/full-audit-2026-07-28.md)
- Master roadmap: [`Cursor Docs/roadmaps/fs-os-external-projects-integration.md`](../fs-os-external-projects-integration.md)
- Status JSON: [`Cursor Docs/inventories/module-status.json`](../../inventories/module-status.json)

## Next Milestones

| Priority | Milestone | Target |
|----------|-----------|--------|
| P0 | Close critical gaps listed above | Raise code % |
| P1 | Sync docs/context with code | docs_status = current |
| P2 | FS-OS bridge (API / MIDI / launch) | integration ≥ 70% |
| P3 | Dashboard live controls for this module | integration ≥ 85% |
