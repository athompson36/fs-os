# Module Roadmap — FS DMX Vision

| Field | Value |
|-------|-------|
| **ID** | `fs-cos-vis` |
| **Category** | Lighting & Visual |
| **Maturity** | late-beta |
| **Tech** | Swift/Metal · macOS |
| **Audit date** | 2026-07-28 |
| **Source roadmap** | `docs/production-and-show-director-todo.md` |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 80% | `████████░░` |
| **Documentation** | 92% | `█████████░` |
| **FS-OS integration** | 86% | `█████████░` |

**Docs status:** current · **Context:** partial · **Tests:** present

## Key Gaps

- Production Gates 3–5 open
- Show Director M5–M8 unfinished
- RDM beyond mock

## FS-OS Integration TODO

1. Wire dashboard Modules meter (done — this page).
2. Expose control surface (REST / MIDI / OSC / plugin) as appropriate for `Swift/Metal · macOS`.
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
