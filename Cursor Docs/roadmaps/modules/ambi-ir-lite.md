# Module Roadmap — ambi-ir-lite

| Field | Value |
|-------|-------|
| **ID** | `ambi-ir-lite` |
| **Category** | Spatial Audio |
| **Maturity** | early |
| **Tech** | Python + SwiftUI |
| **Audit date** | 2026-07-28 |
| **Source roadmap** | `docs/ROADMAP.md` |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 38% | `████░░░░░░` |
| **Documentation** | 15% | `██░░░░░░░░` |
| **FS-OS integration** | 25% | `██░░░░░░░░` |

**Docs status:** missing · **Context:** missing · **Tests:** missing

## Key Gaps

- Empty docs stubs
- No live capture I/O
- Prefer ambi-a_ir

## FS-OS Integration TODO

1. Wire dashboard Modules meter (done — this page).
2. Expose control surface (REST / MIDI / OSC / plugin) as appropriate for `Python + SwiftUI`.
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
