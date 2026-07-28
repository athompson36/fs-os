# Module Roadmap — Voice & Audio Interaction

| Field | Value |
|-------|-------|
| **ID** | `voice-audio` |
| **Category** | FS-OS Core |
| **Maturity** | early |
| **Tech** | Python · in-repo |
| **Audit date** | 2026-07-28 |
| **Source roadmap** | `Cursor Docs/workflows/voice-audio-interaction.md` |

## Completion Meters

| Metric | % | Bar |
|--------|---|-----|
| **Code completion** | 70% | `███████░░░` |
| **Documentation** | 90% | `█████████░` |
| **FS-OS integration** | 40% | `████░░░░░░` |

**Docs status:** current · **Context:** current · **Tests:** missing

## Key Gaps

- Live conversation activation UI shipped (master OFF by default; PTT / wake name / shortcut / MIDI+DMX learn)
- Full STT/TTS hardware soak still needed
- External device HID/Stream Deck wiring is config-ready; OS drivers TBD

## FS-OS Integration TODO

1. Wire dashboard Modules meter (done — this page).
2. Expose control surface (REST / MIDI / OSC / plugin) as appropriate for `Python · in-repo`.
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
