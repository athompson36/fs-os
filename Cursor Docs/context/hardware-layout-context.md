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

## Recommended future docs
- `docs/inventories/hardware-inventory.md`
- `docs/inventories/cable-inventory.md`
- `docs/inventories/port-map.md`
- `docs/workflows/studio-layout-audit.md`
- `docs/templates/signal-flow-template.md`
