# Joué Play + Pro Option — context (Flyover Studio OS)

## Hardware in this studio
- **Joué Play** board (serial on back: *JPLAY-XX-XXXXX*).
- **Pro Option** — unlocks **Joué Editor** for full MIDI/MPE customization (activation process per Joué / email; see [Pro Option Guide](https://www.jouemusic.us/pages/pro-option-guide)).
- **Overlays owned (Flyover):**
  - **Keys**
  - **Piano**
  - **Drum**
  - **Guitar / strings** (fret-style “strings” layout — referred to as *Guitar* pad in Joué docs)
  - **Audio** (Play **Audio** pad — sampling / FX workflow in Joué ecosystem; confirm how much is MIDI vs app/audio-only when talking to Zynthian)

## Local references
- `Joue/Joue_Play_User_Guide.pdf` — factory user guide (binary; not indexed by Cursor; see `Joue/README.md`).

## Official resources (web)
- [Pro Option](https://www.jouemusic.us/products/joue-play-pro-option) / [Pro Option Guide](https://www.jouemusic.us/pages/pro-option-guide)
- **Joué Editor downloads:** [Windows](https://downloads.jouemusic.us/editor/windows) / [macOS](https://downloads.jouemusic.us/editor/macos)
- [Instrument / pad guide](https://jouemusic.us/pages/instrument-guide) (pad layouts and Play app behavior)
- [Play Audio pad](https://jouemusic.us/pages/new-audio-pad) (Audio overlay feature overview)

## MIDI architecture (Pro Editor)
- **Per-zone MIDI:** Note areas can use a defined **MIDI channel**, note range, and velocity curve.
- **Keys & Guitar pads:** **Custom mapping** — per-key or per-string channel, note, and velocity (powerful for splitting across Zynthian chains).
- **Effect areas / ribbons / bubbles:** X, Y, Z → **CC** (or pitch bend), each with **MIDI channel**, CC number, range, absolute/relative, 14-bit option.
- **Transport buttons:** Can send notes, **program change**, **channel change**, CC, pitch — useful for scene/layer switching on Zynthian (`TBD`: map to your rig).
- **MPE:** Optional; uses channel ranges (e.g. 1–16, 1–8, 9–16). If **MPE is on**, multitimbral **single-channel-per-layer** on Zynthian may conflict — choose **either** MPE to one engine **or** classic OMNI/off + fixed channels per overlay; document the chosen mode in the workflow doc.

## Flyover goal
- **Each overlay (conceptually) = one Zynthian “instrument track”** via **fixed MIDI channel per overlay preset**, aligned with Zynthian **chain MIDI channels**. Details and a channel map table: `Cursor Docs/workflows/zynthian-joue-midi-setup.md`.

## Cursor behavior
- When editing MIDI advice, distinguish **factory Play app** behavior vs **Joué Editor (Pro)** behavior.
- Warn when **Y-control** (e.g. default **CC74**) might fight filter cutoff on a Zynthian engine — deactivate axis in Editor or remap CC.
- Preserve user’s overlay names; map **“string”** pad language to **Guitar/strings** overlay in docs.
