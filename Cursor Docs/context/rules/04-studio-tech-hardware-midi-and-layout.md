# 04 — Studio tech: hardware, MIDI, layout

## Physical and signal documentation

- Favor docs that map to the **real room** (see `Cursor Docs/context/hardware-layout-context.md`).
- Separate **physical topology** from **signal topology**, but link them.
- Cable plans should include **labels** and **endpoint pairs**.
- Call out **power**, **analog audio**, **digital audio**, and **data** runs separately where relevant.
- Distinguish **permanent**, **session-temporary**, and **live rig** wiring when documenting.

## MIDI (authoritative reference)

- **Master document:** `Cursor Docs/context/midi-device-layout.md` — physical topology, **16-channel** studio scheme, per-device settings, Studio One / Maschine notes, conflict checklist.
- **USB MIDI:** each device is typically **port-isolated**; channel discipline still helps human clarity.
- **DIN MIDI:** Beatstep Pro → Zynthian; Quantum → HeadRush Core; UM-1 ↔ VFX-SD — **channels must not collide** with the documented map.
- **GM drums:** channel **10** convention for imports/exports where GM applies.
- **HeadRush** from DAW: channel **15** for PC/CC per layout doc; avoid melodic note traffic on that channel for that path.

## Zynthian + Joué + Beatstep Pro

- **Workflow:** `Cursor Docs/workflows/zynthian-joue-midi-setup.md`
- **Context:** `Cursor Docs/context/zynthian-context.md`, `Cursor Docs/context/joue-play-context.md`
- **Joué overlays:** channels **4–8** in the standard map; **one** physical overlay at a time unless another controller is added.
- **BSP → Zynthian (DIN):** channels **11–13** for Seq1 / Seq2 / Drum in the standard map.
- Watch **USB + DIN** duplicate triggering from BSP; filter or disable per MIDI Control Center / DAW when needed.

## Hardware inventory

- **Canonical list:** `Cursor Docs/inventories/hardware-inventory.md` — update when gear is added, moved, or retired.
