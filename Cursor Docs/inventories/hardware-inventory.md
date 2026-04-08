# Hardware inventory — Flyover Studio OS

Single-row-per-item inventory. Update when gear is added, sold, or re-racked. Use `TBD` for unknown fields.

| ID | Manufacturer | Model / item | Category | Role | Location | Serial / ID | Connection / notes | Status |
|----|----------------|--------------|----------|------|----------|-------------|-------------------|--------|
| HW-001 | Zynthian | **V4** | Groovebox / Linux synth | Multitimbral synth host (layers/chains per MIDI channel); USB MIDI from controllers | TBD | TBD | USB to **Joué Play** (class-compliant MIDI); analog/audio routing per Zynthian build; see `Cursor Docs/context/zynthian-context.md` | Active — config in progress |
| HW-002 | Joué | **Play** board | MPE-capable controller (with Pro) | Primary tactile controller for Zynthian; RFID pads swapped physically | TBD | TBD (see back *JPLAY-XX-XXXXX*) | USB to host or Zynthian USB port; **Joué Editor** (macOS/Windows) for MIDI maps | Active |
| HW-003 | Joué | **Pro Option** | Software / firmware unlock | Custom MIDI/MPE maps per pad zone; Joué Editor full edit | N/A | N/A | Activated per Joué process (board serial); see `Cursor Docs/context/joue-play-context.md` | Active |
| HW-004 | Joué | **Keys** pad (overlay) | Overlay | Melodic/scale playing; ribbon + bubble CCs | With kit | TBD | RFID to Play board; assign **dedicated MIDI channel** in Editor for Zynthian layer | Active |
| HW-005 | Joué | **Piano** pad (overlay) | Overlay | 25-key layout; Y-control on keys (default CC74 — verify per engine) | With kit | TBD | Same as above | Active |
| HW-006 | Joué | **Drum** pad (overlay) | Overlay | Pads + XY area + bubble; per-pad notes/CCs | With kit | TBD | Strong candidate for **one fixed MIDI channel** + note map for drum chain on Zynthian | Active |
| HW-007 | Joué | **Guitar / strings** pad (overlay) | Overlay | Fret-style layout; bending/fretless options in Editor | With kit | TBD | Custom mapping per string in Pro Editor | Active |
| HW-008 | Joué | **Audio** pad (overlay) | Overlay / app workflow | In-app audio FX / sampling workflow; may parallel **MIDI** use case for Zynthian — confirm routing | With kit | TBD | May require **separate audio/USB** path vs pure MIDI to Zynthian; document actual signal path when finalized | Active — verify routing |
| HW-009 | Native Instruments | **Maschine Studio** | Controller + DAW | Primary beat-making controller; drives Maschine 3 software; USB MIDI | Desk | TBD | USB to computer; proprietary NI protocol + MIDI; see MIDI layout doc | Active |
| HW-010 | PreSonus | **FaderPort 16** | DAW control surface | 16-fader motorized surface; HUI/MCU for Studio One | Desk | TBD | USB to computer; **not** musical MIDI — DAW control only | Active |
| HW-011 | Behringer | **Poly D** | Analog synth | 4-VCO mono/paraphonic analog synth; USB + DIN MIDI | TBD | TBD | USB to computer; MIDI ch **1**; audio out to interface | Active |
| HW-012 | Arturia | **Beatstep Pro** | Sequencer / controller | 2 melodic sequencers + 1 drum sequencer; USB + DIN MIDI out | Desk | TBD | USB to computer + DIN out → **Zynthian V4**; ch 11/12/13; see MIDI layout | Active |
| HW-013 | Arturia | **MicroFreak** | Digital/analog hybrid synth | Mono synth with digital oscillators + analog filter; USB MIDI | TBD | TBD | USB to computer; MIDI ch **2**; audio out to interface | Active |
| HW-014 | Roland | **UM-1** | USB MIDI adapter | USB ↔ DIN MIDI adapter for legacy gear | TBD | TBD | USB to computer ↔ DIN to **Ensoniq VFX-SD**; bidirectional | Active |
| HW-015 | PreSonus | **Quantum** (audio interface) | Audio interface / MIDI | Primary studio interface; DIN MIDI out to HeadRush Core | Rack | TBD | USB-C/TB to computer (audio); DIN MIDI out → **HeadRush Core** ch 15 | Active |
| HW-016 | HeadRush | **Core** | Amp/FX modeler | Guitar/bass amp & FX processor; receives PC/CC via MIDI | TBD | TBD | DIN MIDI in from **Quantum**; ch **15** for PC/CC; audio out to interface | Active |
| HW-017 | Ensoniq | **VFX-SD** | Synth workstation | 61-key multitimbral synth; bidirectional MIDI via UM-1 | TBD | TBD | DIN MIDI via **Roland UM-1**; primary ch **9**; see MIDI layout | Active |
| HW-018 | Plinky | **Plinky** | Touch synthesizer | Wavetable / granular touch instrument; USB MIDI | TBD | TBD | USB to computer; MIDI ch **3**; see `Cursor Docs/context/plinky-context.md` | Active |

## Related documentation

- **MIDI device layout (master routing + channels):** `Cursor Docs/context/midi-device-layout.md`
- `Cursor Docs/context/guitar-pro-midi-context.md` — Guitar Pro 8, GM drums, MIDI export
- `Cursor Docs/inventories/software-inventory.md` — **SW-001** Guitar Pro 8
- `Cursor Docs/context/zynthian-context.md`
- `Cursor Docs/context/joue-play-context.md`
- `Cursor Docs/workflows/zynthian-joue-midi-setup.md`
- Local references: `Zynthian/zynthian_repo_wiki.txt`, `Joue/Joue_Play_User_Guide.pdf` (PDF not in git — see `Joue/README.md`)

## Configuration goal (in progress)

**Target:** Each Joué **overlay** drives a **distinct Zynthian chain/layer** (multitimbral) via **MIDI channel separation**, using **Joué Editor** (Pro) presets. Only **one** physical overlay sits on the Play board at a time — switching instruments means swapping overlay **or** loading a different Editor preset that matches the active Zynthian snapshot (TBD per workflow preference).
