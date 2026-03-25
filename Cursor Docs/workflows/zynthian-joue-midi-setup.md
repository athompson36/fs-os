# Workflow: Zynthian V4 + Joué Play (Pro) — per-track MIDI

## Objective
Align **Joué Play overlays** with **Zynthian chains/layers** so each overlay’s notes (and agreed CCs) address **one multitimbral part** at a time, using **MIDI channel separation**.

## Preconditions
- Zynthian V4 on current stable firmware (version `TBD` — note on device **Info** screen).
- Joué **Pro Option** active; **Joué Editor** installed ([downloads](https://downloads.jouemusic.us/editor/macos) or Windows).
- USB: Joué Play connected to a host that Zynthian also sees, **or** Play connected **directly** to Zynthian USB (confirm port power — `TBD`).

## Important hardware fact
Only **one** Joué **overlay** physically mounts on the Play board at once. “Five tracks” means **five overlay configurations** (and five Zynthian chains prepared), not five simultaneous Joué surfaces unless you add more controllers.

## Suggested channel map (template — fill in)

| Overlay | Zynthian chain / layer (name) | MIDI channel (1–16) | Engine / patch type (TBD) | Editor preset name (TBD) |
|---------|------------------------------|---------------------|---------------------------|-------------------------|
| Keys | TBD | **1** | TBD | TBD |
| Piano | TBD | **2** | TBD | TBD |
| Drum | TBD | **3** | TBD | TBD |
| Guitar / strings | TBD | **4** | TBD | TBD |
| Audio | TBD | **5** or *N/A* | TBD — confirm MIDI vs audio-only | TBD |

Duplicate this table in your personal session notes when stable.

## Zynthian side (outline)
1. Create **five chains** (or use existing multitimbral snapshot).
2. For each chain, set **MIDI channel** to match the table (see wiki: **MIDI routing / chain options**).
3. Optionally save a **snapshot** named e.g. `Joue-5ch-2026-03` for recall.

## Joué Editor side (outline)
1. For **each overlay**, duplicate the factory preset to a user preset (e.g. `Zynthian-Keys-Ch1`).
2. In **MIDI mapping** / note zones, set **MIDI channel** to the table value for that overlay.
3. **Drum pad:** assign each cell’s note range appropriate for the Zynthian drum engine (or sample player); keep **one channel** unless splitting kicks/snares intentionally.
4. **Guitar pad:** enable **Custom mapping** if per-string channel split is needed (advanced); otherwise single channel.
5. **MPE:** If disabled, use simple **1 channel / overlay**. If enabled for one expressive engine, restrict that engine to the MPE channel range and keep other layers on non-overlapping channels.
6. **Y-axis / CC74:** Disable or remap if Zynthian engine responds badly to brightness/cutoff from finger position.

## Audio pad vs Zynthian
The **Audio** overlay may prioritize **Joué app** sampling/FX. Decide explicitly:
- **A)** MIDI + notes only into Zynthian on channel **N**, or  
- **B)** Audio processed in Joué/app path, **separate** from Zynthian audio mix.  

Record the decision in `hardware-inventory.md` notes for **HW-008**.

## Validation
- [ ] Single overlay on board; strike notes → only **one** Zynthian chain responds.
- [ ] Swap overlay and load matching Editor preset → **different** chain responds on **different** channel.
- [ ] No stuck notes / channel bleed (check Zynthian MIDI filter / active chains).
- [ ] Snapshot + Editor preset names documented.

## Rollback
- Keep a **backup** of Joué Editor preset library and Zynthian snapshot before bulk channel changes.
