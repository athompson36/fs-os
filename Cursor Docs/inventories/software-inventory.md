# Software inventory — Flyover Studio OS

Single-row-per-item inventory for **production-critical applications** (DAWs, notation, controllers, utilities). Expand as licenses and tools are added.

| ID | Vendor | Product | Version | Role | License / machine | Notes | Status |
|----|--------|---------|---------|------|-------------------|-------|--------|
| SW-001 | Arobas Music | **Guitar Pro** | **8** | Primary **tab + score** authoring; **MIDI export** for guitar, bass, keys, and **GM drum** parts | **Key:** `.secrets/license-keys.md` (gitignored) | Canonical context: `Cursor Docs/context/guitar-pro-midi-context.md`; export workflow: `Cursor Docs/workflows/guitar-pro-8-midi-export.md`; storage policy: `Cursor Docs/inventories/license-keys-storage.md` | Active |
| SW-002 | PreSonus | **Studio One** | TBD | Primary DAW — recording, mixing, arrangement, External Instruments | **Key:** `.secrets/license-keys.md` | FaderPort 16 native support; External Instrument routing for Poly D, MicroFreak, Plinky, VFX-SD | Active |
| SW-003 | Native Instruments | **Maschine 3** | TBD | Beat-making, sampling, NI sound library host; runs standalone or as VSTi in Studio One | **Key:** `.secrets/license-keys.md` | Groups A–D for ALLORE; NI expansion packs (West Coast Gold, Lone Forest, Street Swarm, Solar Breeze) | Active |
| SW-004 | Native Instruments | **Traktor Pro** | TBD | DJ performance and library management | **Key:** `.secrets/license-keys.md` | Traktor library toolkit in `tools/traktor-library/`; S2 MK1 controller mapping | Active |
| SW-005 | Arturia | **MIDI Control Center** | Latest | Beatstep Pro configuration — channel assignments, encoder/pad MIDI maps, sequencer settings | Free (bundled) | Set Seq1→ch11, Seq2→ch12, Drum→ch13; USB vs DIN output filtering | Active |
| SW-006 | Joué | **Joué Editor** | Latest | MIDI/MPE mapping for Joué Play overlays (requires Pro Option) | Free (with Pro Option) | Per-overlay channel presets: Keys→ch4, Piano→ch5, Guitar→ch6, Drum→ch7, Audio→ch8 | Active |
| SW-007 | Behringer | **Synthtool** | Latest | Poly D global settings — MIDI channel, transpose, pitch bend range via SysEx | Free | Alternative to manual SysEx commands | Active |
| SW-008 | PreSonus | **Universal Control** | Latest | FaderPort 16 firmware updates + Quantum interface management (UC Surface) | Free | Required for FaderPort firmware; Quantum preamp MIDI control config | Active |

## Related files

- Store **source** scores next to each project (e.g. under `Projects/<project>/scores/` or `Projects/<project>/tablature/`) — path convention `TBD` until standardized.
- **Exports:** `.mid` (MIDI), optional `.pdf` (print), optional `.gp` / package — treat **source** `.gp` as project truth; regenerate MIDI after edits.
- **Manuals:** `Cursor Docs/inventories/manuals-reference.md` — URLs for all hardware/software documentation.
