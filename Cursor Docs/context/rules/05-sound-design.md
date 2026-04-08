# 05 — Sound design

## General principles

- Always give both a **sonic concept** (what it should sound like, what it evokes) and **practical performance notes** (macros, sweet spots, gain staging).
- Ground suggestions in the **actual studio**: installed plugins (`Cursor Docs/context/plugin-ecosystem.md`), preset packs, and real hardware from `hardware-inventory.md`.

## Plinky

- Never overwrite existing **UF2** without an explicit backup plan.
- Reference pack **dependencies**: PRESETS.UF2, SAMPLE files, wavetable UF2 as applicable.
- **Packs:** Deadriot, GrainBlanc, GrainBlanc2, LPZW, Meska, Meska2.
- **Wavetables:** Original_Miunau, Additive_Harmonics, FM_Harmonics, FM_Overtones, FM_Complex, Additive_Drawbar, Additive_Complex, Phase_Vowels, Wavefolder_Meska, VacuumTube_Meska, Spectral_Triangle_Meska.
- **Knob A / Knob B** are macros — document what they do in patch notes.
- **Template:** `Cursor Docs/templates/plinky-patch-note-template.md`.

## HeadRush

- Default thinking: **input → dynamics → drive → amp → cab/IR → modulation → delay → reverb → output**.
- Include: tonal goal, instrument assumption, gain staging, DSP/CPU caution if relevant, control assignment ideas.
- **Live patches:** reliability and level consistency over novelty.
- **Studio patches:** primary chain plus optional experimental branch ideas.

## MIDI routing (studio-wide)

- **Master reference:** `Cursor Docs/context/midi-device-layout.md`.
- USB vs DIN behavior and channel reservations: see **`04-studio-tech-hardware-midi-and-layout.md`** and the MIDI layout doc.

## Zynthian + Joué Play + Beatstep Pro

- **Joué Editor (Pro):** per-overlay channel alignment with Zynthian chains; see workflow doc.
- Prefer **classic channel-per-chain** multitimbral maps unless **MPE** is explicitly required.
- Warn on **CC74 / Y-axis** clashes with engine filters when relevant.

## Guitar Pro 8 → MIDI

- **Authoritative parts** live in **Guitar Pro 8** — not in Cursor as engraving.
- **Context:** `Cursor Docs/context/guitar-pro-midi-context.md`
- **Export steps:** `Cursor Docs/workflows/guitar-pro-8-midi-export.md`
- **GM drums:** keep GM note numbers sensible on export; remap channel at import per target.
- Prefer keeping **`.gp`** and exported **`.mid`** in sync when both are used.

## Plugin chains

- Use only plugins credible for this studio — see **`Cursor Docs/context/plugin-ecosystem.md`**.
- **Vendors (examples):** PreSonus, Waves, iZotope, Native Instruments, FabFilter, Apple, IEM, UJAM, Arturia.
- **Cleanup strategy:** prefer **VST3 Stereo** as default format unless documented otherwise.
- **CPU tiers** when useful: Green = live safe, Yellow = studio only, Red = heavy sound design.
