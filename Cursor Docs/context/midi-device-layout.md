# MIDI device layout — Flyover Studio OS

**Master reference** for physical connections, channel assignments, and DAW/Maschine configuration across all MIDI-capable gear.

---

## 1 — Physical topology

### USB MIDI (direct to computer — each device = its own port)

| Device | USB port name (approx) | Tx / Rx | Notes |
|--------|------------------------|---------|-------|
| NI **Maschine Studio** | *Maschine Studio Virtual Input/Output* | Both | Controller + Maschine 3 sound engine; internal routing handled by Maschine software |
| PreSonus **FaderPort 16** | *PreSonus FP16* | Both | **DAW control surface** (HUI / MCU); not musical MIDI — no channel assignment needed |
| Behringer **Poly D** | *Poly D MIDI* | Both | Analog mono/para synth; receives notes + CC on its set channel |
| Arturia **Beatstep Pro** | *Arturia BeatStep Pro* | Both | Sequencer: **Seq1, Seq2, Drum** each on configurable channels; **also** sends DIN MIDI out |
| Joué **Play** | *Joue Play* | Tx (controller) | Pro Editor sets channel per overlay; one overlay at a time on the board |
| Arturia **MicroFreak** | *Arturia MicroFreak* | Both | Digital/analog hybrid mono synth |
| **Plinky** | *Plinky* | Both | Touch synth; receives on configurable channel |

### DIN MIDI (hardware-to-hardware)

| From | To | Cable / adapter | Direction | Purpose |
|------|----|-----------------|-----------|---------|
| Arturia **Beatstep Pro** DIN OUT | **Zynthian V4** MIDI IN | 5-pin DIN | BSP → Zynthian | BSP sequences drive Zynthian chains directly (standalone jam path) |
| PreSonus **Quantum** MIDI OUT | **HeadRush Core** MIDI IN | 5-pin DIN | Quantum → Core | Program changes + CC for HeadRush patch / scene recall from DAW |
| Roland **UM-1** USB ↔ DIN | **Ensoniq VFX-SD** MIDI IN + OUT | USB (computer) ↔ DIN (VFX-SD) | Bidirectional | Send patches / SysEx to VFX-SD; receive MIDI from VFX-SD keyboard |

### Diagram (text)

```
┌──────────────────────────────────────────────────────────────────┐
│                        COMPUTER (USB)                            │
│  ┌─────────────┐  ┌──────────┐  ┌─────────┐  ┌──────────────┐  │
│  │Maschine Stud│  │Poly D    │  │MicroFrk │  │Plinky        │  │
│  └──────┬──────┘  └────┬─────┘  └────┬────┘  └──────┬───────┘  │
│         │USB           │USB          │USB            │USB        │
│  ┌──────┴──────┐  ┌────┴─────┐  ┌────┴────┐  ┌──────┴───────┐  │
│  │FaderPort 16 │  │Joué Play │  │BeatStep │  │Roland UM-1   │  │
│  │(HUI/MCU)    │  │(Pro)     │  │Pro      │  │  ↕ DIN       │  │
│  └─────────────┘  └──────────┘  └────┬────┘  └──────┬───────┘  │
│                                      │DIN OUT       │DIN       │
└──────────────────────────────────────┼──────────────┼───────────┘
                                       │              │
                               ┌───────▼──────┐  ┌───▼──────────┐
                               │ Zynthian V4  │  │ Ensoniq      │
                               │ (MIDI IN)    │  │ VFX-SD       │
                               └──────────────┘  └──────────────┘

         PreSonus Quantum
              │ MIDI OUT (DIN)
              ▼
         HeadRush Core
              (MIDI IN)
```

---

## 2 — Studio-wide MIDI channel scheme

USB devices are **port-isolated** (each has its own MIDI port in the OS), so channels don't collide across ports. But a **consistent channel convention** prevents confusion when routing in Studio One, Maschine, or standalone hardware.

### Channel map

| Ch | Primary assignment | Port / bus context | Rationale |
|----|--------------------|--------------------|-----------|
| **1** | Behringer **Poly D** | USB: Poly D | Factory default; lead / bass mono synth |
| **2** | Arturia **MicroFreak** | USB: MicroFreak | Second melodic synth (set in MicroFreak MIDI settings) |
| **3** | **Plinky** | USB: Plinky | Third melodic synth (set in Plinky settings) |
| **4** | Joué Play — **Keys** overlay | USB: Joue Play | Set in Joué Editor preset `Zynthian-Keys-Ch4` (or DAW target) |
| **5** | Joué Play — **Piano** overlay | USB: Joue Play | Set in Joué Editor preset |
| **6** | Joué Play — **Guitar/strings** overlay | USB: Joue Play | Set in Joué Editor preset |
| **7** | Joué Play — **Drum** overlay | USB: Joue Play | Or **ch 10** if targeting GM kit — decide per use case |
| **8** | Joué Play — **Audio** overlay | USB: Joue Play | TBD — confirm MIDI vs app-only |
| **9** | Ensoniq **VFX-SD** (primary layer) | USB: Roland UM-1 | VFX-SD multitimbral; additional layers on ch 9–12 if needed |
| **10** | **Drums (GM)** | Any port | GM convention; BSP drum sequencer, Maschine MIDI out, Guitar Pro export |
| **11** | BSP **Seq 1** → Zynthian chain 1 | DIN: BSP → Zynthian | Set in BSP **Seq1** channel setting |
| **12** | BSP **Seq 2** → Zynthian chain 2 | DIN: BSP → Zynthian | Set in BSP **Seq2** channel setting |
| **13** | BSP **Drum** → Zynthian drum chain | DIN: BSP → Zynthian | Or **ch 10** if Zynthian drum engine expects GM |
| **14** | Zynthian expansion chain | DIN (from BSP or future controller) | Reserve for additional Zynthian layers |
| **15** | **HeadRush Core** (PC/CC) | DIN: Quantum → Core | Program changes for patch recall; CC for parameter |
| **16** | Reserved / expansion | — | Future device or MIDI-through routing |

### Key design decisions

1. **Joué overlays on ch 4–8:** Only one overlay is active at a time, but each overlay's Joué Editor preset is saved with its own channel. Swapping overlays automatically changes the channel the board sends on — no menu diving.

2. **BSP on ch 11–13 (Zynthian DIN bus):** Separates BSP→Zynthian traffic from the USB synth channels (1–3). If BSP also sends over USB to the computer, Studio One / Maschine sees the same channels on the BSP USB port — route by **port + channel** in the DAW to avoid cross-talk.

3. **GM drums stay on ch 10:** Maschine, Guitar Pro exports, and any GM module all expect ch 10 for percussion. If BSP's drum track targets Zynthian on ch 13 instead, that's fine — Zynthian doesn't require GM channel 10, just a matching chain assignment.

4. **HeadRush on ch 15:** Keeps program/CC traffic away from melodic data. The Quantum sends this via DIN, not USB — no conflict with computer ports.

5. **VFX-SD on ch 9 (primary):** Room to expand into ch 9–12 for multitimbral use without colliding with synths (1–3) or Joué (4–8).

---

## 3 — Per-device configuration

### Maschine Studio + Maschine 3 (NI)

- **Controller mode:** Maschine Studio operates via NI's proprietary protocol (not generic MIDI controller); no channel config needed on the hardware.
- **MIDI input (from external into Maschine 3):** Preferences → MIDI → enable each USB device as input source; assign **port + channel** per Group/Sound in the Sound's **Input** tab.
- **MIDI output (Maschine → external synth):** Per Sound, set **Output → MIDI → Dest** to the target device port; set channel per the scheme above (e.g. Poly D on ch 1, MicroFreak on ch 2).
- **Maschine as plugin in Studio One:** Runs as VSTi; MIDI routing is handled inside Maschine or via Studio One instrument tracks depending on workflow preference.

### PreSonus FaderPort 16

- **Protocol:** HUI or MCU (set in FaderPort menu + Studio One **External Devices**).
- **Not a musical MIDI device** — no channel assignment. Configure in Studio One: **Studio → External Devices → Add → PreSonus FaderPort 16**.

### Behringer Poly D

- **On the synth:** MIDI channel → **1** (Global settings, usually via front panel menu or Behringer Synth Tool app).
- **In Studio One:** Add **External Instrument** → MIDI output: `Poly D` port, ch **1**; audio return from your interface input where Poly D audio is patched.
- **In Maschine 3:** Sound → Output → MIDI → `Poly D` port, ch **1**.

### Arturia Beatstep Pro

- **On the hardware (or via MIDI Control Center):**
  - Seq 1 channel → **11**
  - Seq 2 channel → **12**
  - Drum channel → **13** (or **10** if targeting GM)
- **USB vs DIN:** BSP sends on **both** USB and DIN simultaneously by default. If you want BSP sequences only on DIN (→ Zynthian) and not cluttering the DAW, disable USB MIDI output in **MIDI Control Center** or filter in your DAW.
- **In Studio One:** If using BSP as a controller (pads/knobs), set its **User** or **Control** mode channels as needed; sequencer channels route to Zynthian via DIN anyway.
- **Zynthian side:** Create chains on ch **11**, **12**, **13** (or **10**) to match.

### Arturia MicroFreak

- **On the synth:** Settings → MIDI → Channel → **2**.
- **In Studio One:** External Instrument → `MicroFreak` port, ch **2**; audio return from interface input.
- **In Maschine 3:** Sound → Output → MIDI → `MicroFreak` port, ch **2**.

### Plinky

- **On the device:** Settings → MIDI channel → **3**.
- **In DAW:** External Instrument → `Plinky` port, ch **3**.

### Joué Play (Pro)

- **Joué Editor** — create **one preset per overlay**, each with a different channel:
  - Keys preset: ch **4**
  - Piano preset: ch **5**
  - Guitar/strings preset: ch **6**
  - Drum preset: ch **7** (or **10** for GM target)
  - Audio preset: ch **8** (or disable MIDI if app-only)
- **In Studio One:** Add Joué as MIDI input; create instrument tracks filtered to specific channels (e.g. ch 4 → synth A, ch 5 → synth B).
- **For Zynthian standalone:** Connect Joué USB directly to Zynthian USB port (bypass computer); Zynthian chains must match the overlay channels above.

### Ensoniq VFX-SD (via Roland UM-1)

- **On the VFX-SD:** MIDI channel assignment is per-program (see owner's manual, MIDI implementation doc in `Ensoniq/ensoniq-vfx-sd/`). Set primary receive channel to **9**. Additional layers can use 9–12.
- **In Studio One:** Add External Instrument → `UM-1` port, ch **9**; audio return from interface.
- **SysEx / bulk dumps:** Use SysEx librarian or Studio One's SysEx capabilities via the UM-1 port; treat original media as immutable per Ensoniq rules.

### HeadRush Core (via Quantum MIDI out)

- **On HeadRush Core:** Global Settings → MIDI → receive channel → **15** (or OMNI if only one DIN source); enable **Program Change** receive.
- **In Studio One:** Create a MIDI track routed to **Quantum MIDI Out**, ch **15**. Send PC messages for rig recall; send CC for parameter automation.
- **No audio return via MIDI** — HeadRush audio comes back through your interface (analog in from Core's outputs).

### Zynthian V4 (via BSP DIN)

- **On Zynthian:** Create chains:
  - Chain 1 on ch **11** (BSP Seq 1)
  - Chain 2 on ch **12** (BSP Seq 2)
  - Chain 3 on ch **13** (BSP Drum)
  - Additional chains on **4–8** if Joué is connected directly to Zynthian USB (matches Joué overlay channels)
- Save snapshot: e.g. `BSP-3ch-2026` or `Joue-5ch-2026`.

---

## 4 — DAW routing summaries

### Studio One

| Track type | Device / port | Channel | Purpose |
|-----------|---------------|---------|---------|
| External Instrument | Poly D | 1 | Play / record Poly D |
| External Instrument | MicroFreak | 2 | Play / record MicroFreak |
| External Instrument | Plinky | 3 | Play / record Plinky |
| External Instrument | UM-1 (VFX-SD) | 9 | Play / record VFX-SD |
| MIDI Track | Quantum MIDI Out | 15 | HeadRush Core PC / CC |
| Instrument (VSTi) | Maschine 3 | — | Internal; Maschine handles sub-routing |
| Control Surface | FaderPort 16 | — | HUI / MCU |
| MIDI Input (from Joué) | Joue Play | 4–8 | Route to instrument tracks or Maschine input |
| MIDI Input (from BSP) | BeatStep Pro (USB) | 11–13 | Monitor / record sequences; DIN copy goes to Zynthian |

### Maschine 3

| Group / Sound | MIDI Out target | Channel | Notes |
|---------------|----------------|---------|-------|
| External: Poly D | Poly D port | 1 | Mono/para; set note range |
| External: MicroFreak | MicroFreak port | 2 | |
| External: Plinky | Plinky port | 3 | |
| External: VFX-SD | UM-1 port | 9 | |
| External: HeadRush | Quantum MIDI Out | 15 | For PC / CC only |
| Internal Groups | — | — | Maschine engine sounds |
| MIDI In (from Joué) | — | Joue Play port, ch 4–8 | Route to Groups/Sounds as input |
| MIDI In (from BSP) | — | BSP port, ch 11–13 | Seq → internal sounds if desired |

---

## 5 — Conflict avoidance checklist

- [ ] **Poly D, MicroFreak, Plinky** each on a unique channel (1, 2, 3) — no overlap.
- [ ] **BSP USB vs DIN:** If BSP sends USB and DIN simultaneously, filter unwanted channels in Studio One's MIDI filter per track to avoid double-triggering.
- [ ] **Joué overlays:** Only one active at a time; channels 4–8 never transmit simultaneously.
- [ ] **GM drums (ch 10):** Reserve for Guitar Pro imports, Maschine MIDI drum export, or any GM module. Don't assign a melodic synth to ch 10.
- [ ] **HeadRush on ch 15:** Avoid sending melodic note data on ch 15 to Quantum MIDI out — PC/CC only.
- [ ] **VFX-SD multitimbral (ch 9+):** If using layers beyond ch 9, avoid colliding with BSP channels (11–13).
- [ ] **Zynthian snapshot** matches BSP channels (11–13) and/or Joué channels (4–8) depending on connection path.
- [ ] **MIDI feedback loops:** If Maschine 3 runs as a plugin inside Studio One, disable MIDI echo / thru on tracks that also feed Maschine's own inputs to prevent loops.

---

## 6 — Cross-references

- Hardware list: `Cursor Docs/inventories/hardware-inventory.md`
- Zynthian context: `Cursor Docs/context/zynthian-context.md`
- Joué context: `Cursor Docs/context/joue-play-context.md`
- HeadRush context: `Cursor Docs/context/headrush-context.md`
- Ensoniq rules: `.cursor/rules/ensoniq.mdc`
- Zynthian–Joué MIDI: `Cursor Docs/workflows/zynthian-joue-midi-setup.md`
- Guitar Pro MIDI export: `Cursor Docs/workflows/guitar-pro-8-midi-export.md`
