# Module Roadmap — AmbiIRverb

| Field | Value |
|-------|-------|
| **ID** | `ambiirverb` |
| **Category** | Spatial Audio |
| **Maturity** | early |
| **Tech** | C++/JUCE · VST3/AU |
| **Audit date** | 2026-07-28 |
| **Source roadmap** | `docs/CURRENT_STATE.md` |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 72% | `███████░░░` |
| **Documentation** | 55% | `██████░░░░` |
| **FS-OS integration** | 50% | `█████░░░░░` |

**Docs status:** stale · **Context:** stale · **Tests:** missing

## Key Gaps

- Docs underclaim code
- No real tests
- v1.1/v2 Atmos not started

## FS-OS Integration TODO

1. Wire dashboard Modules meter (done — this page).
2. Expose control surface (REST / MIDI / OSC / plugin) as appropriate for `C++/JUCE · VST3/AU`.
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
