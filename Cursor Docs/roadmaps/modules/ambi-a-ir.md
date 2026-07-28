# Module Roadmap — ambi-a_ir (Ambi Alice)

| Field | Value |
|-------|-------|
| **ID** | `ambi-a-ir` |
| **Category** | Spatial Audio |
| **Maturity** | late-beta |
| **Tech** | Swift/SwiftUI · macOS/iPadOS |
| **Audit date** | 2026-07-28 |
| **Source roadmap** | `PRODUCTION_ROADMAP.md` |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 82% | `████████░░` |
| **Documentation** | 78% | `████████░░` |
| **FS-OS integration** | 60% | `██████░░░░` |

**Docs status:** partial · **Context:** stale · **Tests:** present

## Key Gaps

- Dual tree confusion
- Hardware validation open
- Root sweep still mock

## FS-OS Integration TODO

1. Wire dashboard Modules meter (done — this page).
2. Expose control surface (REST / MIDI / OSC / plugin) as appropriate for `Swift/SwiftUI · macOS/iPadOS`.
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
