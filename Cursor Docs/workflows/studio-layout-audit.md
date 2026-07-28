# Studio layout audit workflow — Flyover Studio OS

Systematic procedure for **documenting physical studio layout**, verifying cable integrity, updating inventories, and ensuring signal flow matches documentation.

## Purpose

This workflow ensures that **physical reality matches documentation**. Run this audit:

- **After gear moves** — Rack changes, desk rearrangement, cable re-routing.
- **Before a session** — Verify signal flow for a specific project or recording.
- **Quarterly** (recommended) — Catch drift between physical setup and inventories.
- **After cable changes** — Update cable inventory and MIDI/audio routing docs.

---

## Prerequisites

- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md`
- **Cable inventory:** `Cursor Docs/inventories/cable-inventory.md`
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md`
- **Signal flow template:** `Cursor Docs/templates/signal-flow-template.md` (if created for a specific session/project)
- **Manuals reference:** `Cursor Docs/inventories/manuals-reference.md`
- **Camera or phone** — For photos (optional, but helpful for before/after documentation)
- **Cable labels and markers** — For labeling unlabeled cables
- **Notepad or markdown editor** — For capturing updates during audit

---

## Audit checklist

### Phase 1: Hardware verification

**Goal:** Verify all hardware is present, powered, and in documented locations.

- [ ] **Walk through hardware inventory** (`hardware-inventory.md`) — For each item (HW-001 through HW-018), verify:
  - [ ] **Physical presence** — Is the device present and accessible?
  - [ ] **Location** — Does the "Location" column match physical reality? (Update if moved.)
  - [ ] **Serial number** — If "TBD", read serial from device and update inventory.
  - [ ] **Power connection** — Is the device plugged in and powered on (or ready to power on)?
  - [ ] **Physical condition** — Note any damage, dust buildup, or maintenance needs.

**Output:** Updated `hardware-inventory.md` with corrected locations, serials, and status notes.

---

### Phase 2: Cable verification (MIDI and audio)

**Goal:** Verify all documented cables exist, are labeled, and match routing diagrams.

#### MIDI cables (DIN 5-pin)

- [ ] **BSP → Zynthian** (MIDI-001):
  - [ ] Verify physical connection: Beatstep Pro MIDI OUT → Zynthian V4 MIDI IN.
  - [ ] Check cable label: Does label match cable ID?
  - [ ] Test signal: Send MIDI from BSP → Zynthian; verify Zynthian receives notes.
  - [ ] Update cable inventory: Length, condition, notes.

- [ ] **Quantum → HeadRush** (MIDI-002):
  - [ ] Verify physical connection: PreSonus Quantum MIDI OUT → HeadRush Core MIDI IN.
  - [ ] Check cable label.
  - [ ] Test signal: Send MIDI PC/CC from DAW → Quantum → HeadRush; verify patch change.
  - [ ] Update cable inventory.

- [ ] **UM-1 ↔ VFX-SD** (MIDI-003):
  - [ ] Verify bidirectional connection: UM-1 DIN OUT → VFX-SD MIDI IN; VFX-SD MIDI OUT → UM-1 DIN IN.
  - [ ] Check cable label.
  - [ ] Test signal: Send MIDI note from DAW → UM-1 → VFX-SD; verify sound. Send MIDI from VFX-SD keyboard → UM-1 → DAW; verify note reception.
  - [ ] Update cable inventory.

#### USB cables

- [ ] **For each USB device** (Maschine, FaderPort, Poly D, BSP, Joué, MicroFreak, Plinky, UM-1, Quantum):
  - [ ] Verify USB connection to computer (or Zynthian for Joué alternate path).
  - [ ] Check cable condition (frayed, bent connectors, intermittent).
  - [ ] Test MIDI/audio signal (play note, move fader, send MIDI).
  - [ ] Measure cable length (if "TBD" in inventory).
  - [ ] Label cable at both ends (computer end + device end) with cable ID.
  - [ ] Update `cable-inventory.md`: Length, condition, label status.

#### Audio cables (analog)

- [ ] **For each audio connection** (Poly D, MicroFreak, Plinky, VFX-SD, HeadRush, Zynthian → Quantum):
  - [ ] Verify physical connection: Device OUTPUT → Quantum INPUT (note Quantum channel number).
  - [ ] Check cable type (TRS 1/4", TS, XLR, etc.) and condition.
  - [ ] Test signal: Play sound from device; verify level on Quantum input meter.
  - [ ] Measure cable length.
  - [ ] Label cable at both ends with cable ID + Quantum channel (e.g., `AUDIO-001 Poly-D → Q-Ch3`).
  - [ ] Update `cable-inventory.md`: Length, Quantum channel, condition.

#### Power cables

- [ ] **For each device**, verify power cable:
  - [ ] Power cable type (IEC, barrel plug, USB power, etc.).
  - [ ] Power source (AC outlet, power strip, USB hub, etc.).
  - [ ] Cable condition (frayed, overheating, ground lift issues).
  - [ ] Label cable with cable ID (power cables often unlabeled).
  - [ ] Update `cable-inventory.md`: Type, length, condition.

**Output:** Updated `cable-inventory.md` with lengths, Quantum channel assignments, cable conditions, and label status.

---

### Phase 3: MIDI routing verification

**Goal:** Verify MIDI channel assignments and physical topology match `midi-device-layout.md`.

#### USB MIDI devices (port-isolated)

- [ ] **Poly D** (USB) — MIDI ch **1**:
  - [ ] Verify on device: Poly D menu → MIDI channel → 1.
  - [ ] Test in DAW: Send MIDI note on ch 1 to Poly D port → verify sound.

- [ ] **MicroFreak** (USB) — MIDI ch **2**:
  - [ ] Verify on device: MicroFreak settings → MIDI → Channel → 2.
  - [ ] Test in DAW.

- [ ] **Plinky** (USB) — MIDI ch **3**:
  - [ ] Verify on device: Plinky settings → MIDI channel → 3.
  - [ ] Test in DAW.

- [ ] **Joué Play** (USB) — MIDI ch **4–8** (per overlay):
  - [ ] Verify in Joué Editor: Each overlay preset has unique channel (Keys=4, Piano=5, Guitar=6, Drum=7, Audio=8).
  - [ ] Test: Load overlay preset → send MIDI from Joué → verify DAW receives on correct channel.

- [ ] **VFX-SD** (via UM-1, USB) — MIDI ch **9**:
  - [ ] Verify on device: VFX-SD menu → MIDI channel → 9.
  - [ ] Test in DAW.

#### DIN MIDI devices

- [ ] **Beatstep Pro** (DIN OUT → Zynthian) — MIDI ch **11, 12, 13**:
  - [ ] Verify on device (or MIDI Control Center): Seq1=11, Seq2=12, Drum=13.
  - [ ] Verify on Zynthian: Chains on ch 11, 12, 13 (or snapshot loaded).
  - [ ] Test: Run BSP sequence → verify Zynthian receives and plays notes.

- [ ] **Quantum MIDI OUT** → **HeadRush Core** — MIDI ch **15**:
  - [ ] Verify on HeadRush: Global Settings → MIDI → receive channel → 15 (or OMNI).
  - [ ] Test: Send MIDI PC from DAW on ch 15 → verify HeadRush changes patch.

#### Conflict check

- [ ] **No channel collisions** — Verify no two melodic devices share the same channel (except GM drums on ch 10, which is intentional).
- [ ] **GM drums reserved on ch 10** — Verify no melodic synth is assigned to ch 10.
- [ ] **BSP USB vs DIN** — If BSP sends on both USB and DIN simultaneously, verify DAW filters unwanted USB channels (or disable USB MIDI output in MIDI Control Center).

**Output:** Corrected MIDI channel assignments in `hardware-inventory.md` and `midi-device-layout.md`.

---

### Phase 4: Audio routing verification (Quantum inputs)

**Goal:** Document which Quantum input channel each synth/amp is patched to.

- [ ] **For each External Instrument** (Poly D, MicroFreak, Plinky, VFX-SD, HeadRush, Zynthian):
  - [ ] Note Quantum input channel number (e.g., Input 3/4 for stereo, Input 7 for mono).
  - [ ] Verify in Studio One: External Instrument track → Audio Input → Quantum Ch X.
  - [ ] Test signal path: Play note on synth → verify audio in DAW track meter.
  - [ ] Update `cable-inventory.md` Notes column with Quantum channel (e.g., `AUDIO-001 Poly-D → Q-Ch3`).

**Output:** Quantum input channel assignments documented in `cable-inventory.md` and `midi-device-layout.md` DAW routing tables.

---

### Phase 5: Cable organization audit

**Goal:** Verify cables follow separation rules and are properly dressed.

- [ ] **Power / audio separation**:
  - [ ] Verify AC power cables are physically separate from audio signal cables (minimize hum/interference).
  - [ ] Note any power cables running parallel to audio cables (relocate if possible).

- [ ] **Digital / analog separation**:
  - [ ] Verify USB and MIDI cables are routed away from analog audio runs where possible.

- [ ] **Cable dress**:
  - [ ] Check for strain on connectors (cables pulling on jacks, tight bends near connectors).
  - [ ] Verify cables are secured with Velcro ties or cable wraps (not zip ties that can damage cables).
  - [ ] Note any loose cables that need securing.

- [ ] **Cable labeling**:
  - [ ] Verify each cable has labels at **both ends** with cable ID (e.g., `MIDI-001 BSP→Zyn`, `MIDI-001 Zyn IN`).
  - [ ] Label unlabeled cables during audit (use cable tags or heat-shrink labels).

**Output:** Updated `cable-inventory.md` with cable organization notes and label status.

---

### Phase 6: Documentation photo session (optional but recommended)

**Goal:** Capture visual record of current layout for future reference.

- [ ] **Take photos**:
  - [ ] **Rack front/rear** — Full rack view showing all mounted gear.
  - [ ] **Desk top view** — Controller layout (Maschine, FaderPort, BSP, Joué, etc.).
  - [ ] **Cable runs** — Overhead or side view showing cable routing (power, MIDI, audio).
  - [ ] **Per-device close-ups** — Rear panel connections for each synth/interface (shows cable IDs on labels).

- [ ] **Save photos**:
  - [ ] Create folder: `Studio Layout Photos/<date>/`
  - [ ] Name files: `<date>-rack-front.jpg`, `<date>-desk-top.jpg`, etc.
  - [ ] Add README.md in photo folder with caption notes (e.g., "Rack layout after Zynthian addition").

- [ ] **Reference photos in documentation**:
  - [ ] Optional: Link photos in `hardware-inventory.md` or `cable-inventory.md` (e.g., `See Studio Layout Photos/2026-07-28/ for current layout`).

**Output:** Visual archive of studio layout; helpful for troubleshooting, insurance, and before/after comparisons.

---

## Post-audit updates

### Update all affected documentation

After completing the audit, update these files with corrected information:

- [ ] **`hardware-inventory.md`** — Locations, serials, connection notes, status.
- [ ] **`cable-inventory.md`** — Lengths, Quantum channels, conditions, label status.
- [ ] **`midi-device-layout.md`** — MIDI channel assignments, physical topology, DAW routing tables.
- [ ] **Signal flow template** (if using for a specific project) — Verify template matches current routing.

### Commit changes to version control

- [ ] **Stage changes:** `git add Cursor\ Docs/inventories/`
- [ ] **Commit:** `git commit -m "Studio layout audit <date>: Update hardware, cable, MIDI inventories"`
- [ ] **Push:** `git push`

**Why version control?** Audit snapshots create a historical record of studio layout changes. If something breaks or sounds wrong after a move, you can diff inventories to see what changed.

---

## Troubleshooting common audit findings

### Device not receiving MIDI

- **Check MIDI channel** — Device setting vs DAW/controller channel.
- **Check MIDI cable** — Swap cable; test with known-good cable.
- **Check USB connection** — Reseat USB cable; try different USB port.
- **Check MIDI port in DAW** — Verify correct MIDI port is selected (USB devices are port-isolated).

### Audio not reaching DAW

- **Check Quantum input channel** — Verify cable is patched to correct Quantum input.
- **Check cable integrity** — Swap audio cable; test with known-good cable.
- **Check device output level** — Some synths have output level knobs (Poly D, MicroFreak, etc.).
- **Check DAW input monitoring** — Enable input monitoring on External Instrument track.

### Hum or noise on audio

- **Power / audio cable separation** — Move AC power cables away from audio signal cables.
- **Ground loop** — Try lifting ground on one device (use ground lift adapter; check safety first).
- **Bad cable** — Swap audio cable with known-good shielded cable (TRS for balanced, TS for unbalanced).

### MIDI double-triggering (BSP)

- **BSP sends USB + DIN simultaneously** — Disable USB MIDI output in Arturia MIDI Control Center, or filter BSP USB port in DAW's MIDI input filters.

### Joué overlay not changing MIDI channel

- **Editor preset not saved to overlay** — Re-save preset in Joué Editor; write preset to overlay RFID memory.
- **Wrong preset loaded** — Joué may have multiple presets per overlay; verify correct preset is active.

---

## Related documentation

- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md`
- **Cable inventory:** `Cursor Docs/inventories/cable-inventory.md`
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md`
- **Signal flow template:** `Cursor Docs/templates/signal-flow-template.md`
- **Manuals reference:** `Cursor Docs/inventories/manuals-reference.md`
- **Studio Tech rules:** `Cursor Docs/context/rules/04-studio-tech-hardware-midi-and-layout.md`

---

## Audit frequency recommendations

| Audit scope | Frequency | Trigger |
|-------------|-----------|---------|
| **Full audit** (all phases) | Quarterly | Routine maintenance |
| **Partial audit** (cable + MIDI) | After gear move | Rack change, desk rearrangement |
| **Spot check** (single device) | As needed | Troubleshooting, new gear added |
| **Photo session** | After major changes | New rack, room move, cable overhaul |

---

## Quick reference card

| Phase | Key tasks | Output documents |
|-------|-----------|------------------|
| 1. Hardware | Verify presence, location, serials, power | `hardware-inventory.md` |
| 2. Cables | Verify connections, label, measure, test signal | `cable-inventory.md` |
| 3. MIDI | Verify channels, test signal, check conflicts | `midi-device-layout.md` |
| 4. Audio | Verify Quantum inputs, test signal, update tables | `cable-inventory.md`, `midi-device-layout.md` |
| 5. Organization | Verify separation rules, cable dress, labeling | `cable-inventory.md` |
| 6. Photos | Capture layout, cable runs, device connections | `Studio Layout Photos/<date>/` |

---

*This workflow supports Studio Tech mode. Regular audits prevent documentation drift and catch issues before they disrupt sessions.*
