# Workflow: Zynthian V4 + Joué Play (Pro) — per-track MIDI

## Objective
Align **Joué Play overlays** with **Zynthian chains/layers** so each overlay's notes (and agreed CCs) address **one multitimbral part** at a time, using **MIDI channel separation**.

> **Master MIDI reference:** `Cursor Docs/context/midi-device-layout.md` — the channel assignments below follow the studio-wide scheme defined there.

## Preconditions
- Zynthian V4 on current stable firmware (version `TBD` — note on device **Info** screen).
- Joué **Pro Option** active; **Joué Editor** installed ([downloads](https://downloads.jouemusic.us/editor/macos) or Windows).
- **Connection path A (standalone):** Joué Play USB → Zynthian USB port (direct; no computer required).
- **Connection path B (DAW):** Joué Play USB → Computer; route to Zynthian via MIDI-through software or simply play DAW instruments.
- Arturia **Beatstep Pro** DIN OUT → Zynthian MIDI IN (standalone sequencing path).

## Important hardware fact
Only **one** Joué **overlay** physically mounts on the Play board at once. "Five tracks" means **five overlay configurations** (and five Zynthian chains prepared), not five simultaneous Joué surfaces unless you add more controllers.

## Channel map (aligned with studio-wide scheme)

### Joué Play → Zynthian (direct USB or via computer)

| Overlay | Zynthian chain / layer (name) | MIDI channel | Engine / patch type (TBD) | Joué Editor preset name (TBD) |
|---------|------------------------------|-------------|---------------------------|-------------------------------|
| Keys | TBD | **4** | TBD | `Zynthian-Keys-Ch4` |
| Piano | TBD | **5** | TBD | `Zynthian-Piano-Ch5` |
| Guitar / strings | TBD | **6** | TBD | `Zynthian-Guitar-Ch6` |
| Drum | TBD | **7** | TBD (or GM kit) | `Zynthian-Drum-Ch7` |
| Audio | TBD | **8** or *N/A* | TBD — confirm MIDI vs audio-only | `Zynthian-Audio-Ch8` |

### Beatstep Pro → Zynthian (DIN MIDI)

| BSP track | Zynthian chain / layer (name) | MIDI channel | Engine / patch type (TBD) |
|-----------|------------------------------|-------------|---------------------------|
| Seq 1 | TBD | **11** | TBD |
| Seq 2 | TBD | **12** | TBD |
| Drum | TBD | **13** | TBD (or GM kit) |

### Combined Zynthian snapshot

When both Joué and BSP are connected, Zynthian should have **up to 8 chains** ready (ch 4–8 from Joué, ch 11–13 from BSP). Save as snapshot: `Joue-BSP-8ch-2026`.

## Zynthian side (outline)
1. Create chains for **each channel** that will be active (up to 8; see tables above).
2. For each chain, set **MIDI channel** to match the table (see wiki: **MIDI routing / chain options**).
3. Save a **snapshot** for each connectivity scenario:
   - `Joue-5ch-2026` — Joué-only setup (ch 4–8).
   - `BSP-3ch-2026` — BSP-only sequencing (ch 11–13).
   - `Joue-BSP-8ch-2026` — combined (ch 4–8 + 11–13).

## Joué Editor side (outline)
1. For **each overlay**, duplicate the factory preset to a user preset (e.g. `Zynthian-Keys-Ch4`).
2. In **MIDI mapping** / note zones, set **MIDI channel** to the table value for that overlay.
3. **Drum pad:** assign each cell's note range appropriate for the Zynthian drum engine (or sample player); keep **one channel** (ch 7) unless splitting kicks/snares intentionally.
4. **Guitar pad:** enable **Custom mapping** if per-string channel split is needed (advanced); otherwise single channel (ch 6).
5. **MPE:** If disabled, use simple **1 channel / overlay**. If enabled for one expressive engine, restrict that engine to the MPE channel range and keep other layers on non-overlapping channels.
6. **Y-axis / CC74:** Disable or remap if Zynthian engine responds badly to brightness/cutoff from finger position.

## Audio pad vs Zynthian
The **Audio** overlay may prioritize **Joué app** sampling/FX. Decide explicitly:
- **A)** MIDI + notes only into Zynthian on channel **8**, or
- **B)** Audio processed in Joué/app path, **separate** from Zynthian audio mix.

Record the decision in `hardware-inventory.md` notes for **HW-008**.

## Beatstep Pro notes
- BSP sends on **both** USB (to computer) and DIN (to Zynthian) simultaneously by default.
- To prevent double-triggering in the DAW, either filter BSP USB channels in Studio One or disable USB MIDI output for the sequencer tracks in **MIDI Control Center**.
- Configure in MIDI Control Center: Seq1 → ch **11**, Seq2 → ch **12**, Drum → ch **13**.

## Validation
- [ ] Single Joué overlay on board; strike notes → only **one** Zynthian chain responds on expected channel.
- [ ] Swap overlay and load matching Editor preset → **different** chain responds on **different** channel.
- [ ] BSP Seq 1 plays Zynthian chain on ch 11; Seq 2 on ch 12; Drum on ch 13.
- [ ] No stuck notes / channel bleed (check Zynthian MIDI filter / active chains).
- [ ] Snapshot + Editor preset names documented.
- [ ] No crosstalk between Joué channels (4–8) and BSP channels (11–13) on Zynthian.

## Rollback
- Keep a **backup** of Joué Editor preset library and Zynthian snapshot before bulk channel changes.
