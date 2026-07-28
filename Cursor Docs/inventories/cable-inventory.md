# Cable inventory — Flyover Studio OS

Single-row-per-cable inventory for **studio-wide physical connections**. Tracks audio, MIDI, USB, power, and data cables. Update when cables are added, moved, or retired.

## Quick reference

- **Total cables tracked:** TBD (update as inventory progresses)
- **Last audit date:** 2026-07-28 (initial creation)
- **Cable labeling scheme:** TBD (recommend physical labels matching cable ID)

---

## MIDI cables (DIN 5-pin)

| Cable ID | Type | Length | From | To | Purpose | Status | Notes |
|----------|------|--------|------|----|---------| -------|-------|
| MIDI-001 | DIN 5-pin | TBD | Arturia Beatstep Pro MIDI OUT | Zynthian V4 MIDI IN | BSP sequences → Zynthian chains (ch 11/12/13) | Active | Standalone jam path; BSP also sends USB to computer |
| MIDI-002 | DIN 5-pin | TBD | PreSonus Quantum MIDI OUT | HeadRush Core MIDI IN | Program change + CC from DAW → HeadRush patch recall | Active | Ch 15; Studio One sends PC/CC via Quantum |
| MIDI-003 | DIN 5-pin (bidirectional) | TBD | Roland UM-1 DIN | Ensoniq VFX-SD MIDI IN + OUT | Computer ↔ VFX-SD (SysEx, patches, keyboard MIDI) | Active | Bidirectional; UM-1 USB to computer; VFX-SD primary ch 9 |

---

## USB cables

| Cable ID | Type | Length | From | To | Purpose | Status | Notes |
|----------|------|--------|------|----|---------| -------|-------|
| USB-001 | USB-A to B (or C) | TBD | Computer USB port | NI Maschine Studio | Controller + MIDI | Active | Proprietary NI protocol + MIDI; *Maschine Studio Virtual Input/Output* |
| USB-002 | USB-A to B (or C) | TBD | Computer USB port | PreSonus FaderPort 16 | DAW control surface | Active | HUI/MCU protocol; **not** musical MIDI |
| USB-003 | USB-A to B (or C) | TBD | Computer USB port | Behringer Poly D | MIDI | Active | USB MIDI ch 1; audio via separate cables |
| USB-004 | USB-A to B (or C) | TBD | Computer USB port | Arturia Beatstep Pro | MIDI + control | Active | USB + DIN out simultaneously; ch 11/12/13 |
| USB-005 | USB-A to B (or C) | TBD | Computer USB port | Joué Play | MIDI controller | Active | Joué Pro Editor for presets; ch 4–8 per overlay |
| USB-006 | USB-A to B (or C) | TBD | Computer USB port | Arturia MicroFreak | MIDI | Active | USB MIDI ch 2; audio via separate cables |
| USB-007 | USB-A to B (or C) | TBD | Computer USB port | Plinky | MIDI | Active | USB MIDI ch 3; audio via separate cables |
| USB-008 | USB-A to B (or C) | TBD | Computer USB port | Roland UM-1 | USB ↔ DIN MIDI adapter | Active | Adapter for Ensoniq VFX-SD; bidirectional |
| USB-009 | USB-C or Thunderbolt | TBD | Computer USB-C/TB port | PreSonus Quantum | Audio interface + MIDI | Active | Primary studio interface; audio + DIN MIDI out |
| USB-010 | USB-A to B (or C) | TBD | Joué Play USB (alternate) | Zynthian V4 USB | Direct MIDI to Zynthian (bypass computer) | Optional | Standalone workflow; Joué → Zynthian for ch 4–8 layers |

---

## Audio cables (analog)

| Cable ID | Type | Length | From | To | Purpose | Status | Notes |
|----------|------|--------|------|----|---------| -------|-------|
| AUDIO-001 | TRS 1/4" (pair or stereo) | TBD | Behringer Poly D OUTPUT | PreSonus Quantum INPUT | Poly D audio → DAW | Active | Ch TBD on Quantum; External Instrument in Studio One |
| AUDIO-002 | TRS 1/4" (pair or stereo) | TBD | Arturia MicroFreak OUTPUT | PreSonus Quantum INPUT | MicroFreak audio → DAW | Active | Ch TBD on Quantum |
| AUDIO-003 | TRS 1/4" (mono or stereo) | TBD | Plinky OUTPUT | PreSonus Quantum INPUT | Plinky audio → DAW | Active | Ch TBD on Quantum |
| AUDIO-004 | TRS 1/4" (pair or stereo) | TBD | Ensoniq VFX-SD OUTPUT | PreSonus Quantum INPUT | VFX-SD audio → DAW | Active | Ch TBD on Quantum |
| AUDIO-005 | TRS 1/4" (pair or stereo) | TBD | HeadRush Core OUTPUT | PreSonus Quantum INPUT | HeadRush processed guitar/bass → DAW | Active | Ch TBD on Quantum |
| AUDIO-006 | TRS 1/4" (pair or stereo) | TBD | Zynthian V4 OUTPUT | PreSonus Quantum INPUT (or mixer) | Zynthian synth audio → DAW | Active | Ch TBD on Quantum; analog out from Zynthian build |
| AUDIO-007 | TS 1/4" (instrument cable) | TBD | Guitar / bass | HeadRush Core INPUT | Instrument → amp/FX modeling | Active | Hi-Z instrument input |

---

## Power cables

| Cable ID | Type | Length | From | To | Purpose | Status | Notes |
|----------|------|--------|------|----|---------| -------|-------|
| PWR-001 | IEC C13 (standard) | TBD | AC outlet / power strip | PreSonus Quantum | Power | Active | Main audio interface |
| PWR-002 | Barrel plug (or USB) | TBD | AC adapter / USB | Zynthian V4 | Power | Active | Check Zynthian V4 spec for power input type |
| PWR-003 | USB or barrel plug | TBD | AC adapter / USB | Joué Play | Power | Active | May be USB-powered or separate adapter |
| PWR-004 | IEC or barrel plug | TBD | AC outlet / power strip | HeadRush Core | Power | Active | Amp modeler power |
| PWR-005 | IEC or barrel plug | TBD | AC outlet / power strip | Ensoniq VFX-SD | Power | Active | Vintage gear; verify voltage / grounding |
| PWR-006 | AC adapter | TBD | AC outlet / power strip | Behringer Poly D | Power | Active | External PSU |
| PWR-007 | USB or AC adapter | TBD | AC outlet / USB | Arturia Beatstep Pro | Power | Active | Check spec for USB vs adapter |
| PWR-008 | USB or AC adapter | TBD | AC outlet / USB | Arturia MicroFreak | Power | Active | Check spec |
| PWR-009 | USB power | TBD | USB port or adapter | Plinky | Power | Active | USB-powered synth |
| PWR-010 | USB or AC adapter | TBD | AC outlet / USB | NI Maschine Studio | Power | Active | Check spec; may be USB-powered |

---

## Cable organization notes

### Separation rules (Studio Tech mode)

1. **Power / audio separation:** Keep AC power cables physically separate from audio signal cables to minimize hum and interference.
2. **Digital / analog separation:** Where possible, route USB and MIDI cables away from analog audio runs.
3. **Cable dress:** Secure cables to prevent strain on connectors; label both ends with cable ID for troubleshooting.

### Labeling recommendations

- Use **cable tags** or **heat-shrink labels** with the cable ID from this inventory.
- For MIDI and USB, label **both ends** (e.g., `MIDI-001 BSP→Zyn` and `MIDI-001 Zyn IN`).
- For audio, note the **Quantum input channel** on the tag (e.g., `AUDIO-001 Poly-D → Q-Ch3`).

### Cable coiling and storage

- **Active cables:** Velcro ties or cable wraps; avoid kinks.
- **Spare cables:** Store in labeled bins by type (MIDI / USB / Audio / Power).
- **Retired cables:** Move to separate storage; update Status column to `Retired`.

---

## Pending verification (TBD fields to complete)

- [ ] Cable lengths (measure or estimate for each)
- [ ] Quantum input channel assignments for each External Instrument (update `Notes` column)
- [ ] Zynthian V4 power input type (barrel plug size / voltage, or USB-C PD)
- [ ] Joué Play power source (USB-powered vs AC adapter)
- [ ] Power cable types for all gear (IEC, barrel plug sizes, USB-C PD, etc.)
- [ ] Physical cable labeling implementation (add label date to `Notes` when complete)
- [ ] Total cable count (update Quick reference after first full audit)

---

## Related documentation

- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md`
- **MIDI device layout (topology + channels):** `Cursor Docs/context/midi-device-layout.md`
- **Signal flow template:** `Cursor Docs/templates/signal-flow-template.md`
- **Studio Tech rules:** `Cursor Docs/context/rules/04-studio-tech-hardware-midi-and-layout.md`

---

## Workflow for cable changes

When adding, moving, or retiring a cable:

1. **Before:** Document the current state (which cable, where it goes).
2. **Change:** Make the physical change; test the connection.
3. **After:** Update this inventory (new row or edit existing row).
4. **Label:** Add or update physical cable label to match inventory.
5. **Cross-reference:** If the change affects signal flow or MIDI routing, update `midi-device-layout.md` or `signal-flow-template.md`.

---

## Future enhancements

- Expand **Audio cables** section with specific Quantum input channel assignments once finalized.
- Add **network cables** (Ethernet) if Zynthian or other devices use wired network for patches/updates.
- Track **spare cables** in a separate section or spreadsheet if inventory grows large.
- Optional: **cable condition** column (new, good, worn, needs replacement).
