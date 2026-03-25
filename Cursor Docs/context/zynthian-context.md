# Zynthian context (Flyover Studio OS)

## Hardware
- **Zynthian V4** — open Linux-based synth / FX / groovebox platform ([project site](https://zynthian.org/), [GitHub org](https://github.com/zynthian)).

## Local references
- `Zynthian/zynthian_repo_wiki.txt` — quick links to repo and wiki.

## Official documentation (web)
- **User guide (UI V1/V4):** [Zynthian UI User Guide - V1/V4](https://wiki.zynthian.org/index.php/Zynthian_UI_User_Guide_-_V1/V4)
- **Users guide index:** [Zynthian Users Guide](https://wiki.zynthian.org/index.php/Zynthian_Users_Guide)
- **Chains / MIDI:** layers and chains are assigned **MIDI channels** for multitimbral control; see wiki sections on chains, MIDI learn, and multitimbral operation ([example topic — Discourse](https://discourse.zynthian.org/t/multitimbral-layers/8819)).

## Integration with Joué Play
- Zynthian accepts **USB MIDI** from class-compliant controllers; Joué Play presents as a USB MIDI device.
- **Design pattern:** Create **one synth chain per “instrument track”** (layer), each listening on a **unique MIDI channel (1–16)**. In **Joué Editor** (requires **Pro Option**), assign each **overlay preset** so note and CC traffic uses the channel that matches the intended chain.
- **Constraint:** The Play board holds **one physical overlay** at a time. To use “all five overlays” as five conceptual tracks, typical workflows are: (1) swap overlay + matching Zynthian state, or (2) use **scenes/setlists** on Zynthian that expect a given channel map, or (3) add a **second MIDI controller** for simultaneous multi-hand performance — document whichever you standardize on in `zynthian-joue-midi-setup.md`.

## Cursor behavior
- Prefer **wiki-accurate** routing language (chains, layers, MIDI channel, USB MIDI).
- Do not guess Zynthian engine parameters; mark `TBD` unless confirmed from the device or wiki.
- When suggesting MIDI maps, keep **MPE** implications in mind if enabled on Joué (multiple channels per gesture) vs **classic** single-channel multitimbral layout.
