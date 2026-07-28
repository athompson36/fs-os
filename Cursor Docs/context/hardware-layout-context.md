# Hardware, Layout, and Cabling Context

## Purpose
This project should support physical studio optimization, not just digital asset management.

## Cursor should be able to help with
- rack and desk layout planning
- signal-flow documentation
- cable manifest creation
- labeling conventions
- power/network/audio separation planning
- redundancy planning for live or session-critical devices
- move/add/change documentation after physical changes

## Working principles
- favor documentation that maps to the real room
- separate physical topology from signal topology, but link them
- every cable plan should include label names and endpoint pairs
- power, data, and analog audio runs should be called out separately
- keep a clear distinction between:
  - permanent wiring
  - temporary session wiring
  - live rig wiring

## Inventories and templates
- **Hardware:** `Cursor Docs/inventories/hardware-inventory.md` (18 items: Zynthian, Joué Play + Pro + 5 overlays, Maschine Studio, FaderPort 16, Poly D, BSP, MicroFreak, Plinky, UM-1, Quantum, HeadRush Core, VFX-SD).
- **MIDI device layout (master):** `Cursor Docs/context/midi-device-layout.md` — physical topology, studio-wide channel scheme (ch 1–16), per-device config, DAW routing tables.
- **Software:** `Cursor Docs/inventories/software-inventory.md` (**Guitar Pro 8**).
- **Zynthian / Joué MIDI workflow:** `Cursor Docs/workflows/zynthian-joue-midi-setup.md`
- **Guitar Pro → MIDI:** `Cursor Docs/workflows/guitar-pro-8-midi-export.md`

## Existing reference docs
- **Manuals index:** `Cursor Docs/inventories/manuals-reference.md` — official user manuals, MIDI implementation charts, and reference URLs for all 18 hardware items + key software.

## Recommended future docs
- `Cursor Docs/inventories/cable-inventory.md`
- `Cursor Docs/inventories/port-map.md`
- `Cursor Docs/workflows/studio-layout-audit.md`
- `Cursor Docs/templates/signal-flow-template.md`
