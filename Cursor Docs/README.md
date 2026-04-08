# Flyover Studio Cursor Context Pack

This pack turns the existing **Flyover Studio OS** archive into a Cursor-ready studio utility layer focused on:

- studio document management
- patch and sound-design assistance
- songwriting support
- hardware, layout, and cabling organization
- safe handling of backup media, firmware, and preset libraries

## What was scanned

The source archive contains these major content areas:

- **FS-Plugin-List**
  - `FS_Complete_Plugin_Inventory_PreCleanup.xlsx`
  - `Flyover_Studios_Plugin_Cleanup_Strategy.md`
- **Plinky** preset libraries and wavetable packs
- **Ensoniq** VFX-SD and Mirage manuals, MIDI docs, and Gotek/USB backup media
- **Headrush** model PDF, expanded model spreadsheet (see `Headrush/`)
- **Arturia** folder placeholder for future content
- **Projects** — per-project Cursor context for active music work (e.g. ALLORE, Flyover States / Drew Spaceman); see `Cursor Docs/inventories/projects-index.md`
- **Zynthian** — V4 quick links + README; full context in `Cursor Docs/context/zynthian-context.md`
- **Joue** — Play user guide PDF + README; context in `Cursor Docs/context/joue-play-context.md`; equipment row in `Cursor Docs/inventories/hardware-inventory.md`
- **Notation / MIDI** — **Guitar Pro 8** (TAB + score + **GM drums** + `.mid` export): `Cursor Docs/context/guitar-pro-midi-context.md`, `Cursor Docs/workflows/guitar-pro-8-midi-export.md`, `Cursor Docs/inventories/software-inventory.md`
- **Song scratch pads** (Markdown per instrument, Maschine 16-step drums): `Cursor Docs/templates/project-instrument-scratch-pads.md` — e.g. `Projects/ALLORE/Let Me Vibe/scratch/`

## High-value facts pulled into context

- Plugin inventory workbook includes **191 effect plugins**, **30 instrument plugins**, and **105 NI library items**.
- Plinky preset packs currently visible: Deadriot, GrainBlanc, GrainBlanc2, LPZW, Meska, Meska2, wavetables.
- Plinky wavetable folders currently visible: Wavetable_01_Original_Miunau, Wavetable_02_Additive_Harmonics, Wavetable_03_FM_Harmonics, Wavetable_04_FM_Overtones, Wavetable_05_FM_Complex, Wavetable_06_Additive_Drawbar, Wavetable_07_Additive_Complex, Wavetable_08_Phase_Vowels, Wavetable_09_Wavefolder_Meska, Wavetable_10_VacuumTube_Meska, Wavetable_11_Spectral_Triangle_Meska.
- Ensoniq section includes VFX-SD service/manual/MIDI docs and Mirage backup media.

## Authoritative agent rules

- **Entry point:** `Cursor Docs/context/rules.md`
- **Modules:** `Cursor Docs/context/rules/*.md` (mandate, safety, modes, librarian, MIDI, sound design, songwriting, Ensoniq, workflows/dashboard, secrets)
- AI agents **must follow** these files. They **must not edit** them (or `.cursor/rules/*.mdc`) **unless you explicitly approve** a rules update. See `Cursor Docs/context/rules/00-agent-mandate-and-change-control.md`.

## How to use this pack in Cursor

1. Drop this pack into the root of your Cursor project.
2. Merge `.cursor/rules/` into your project rules folder.
3. Keep `Cursor Docs/context/` (or `docs/context/` after restructure) committed so Cursor always has stable studio memory — including **`context/rules.md`** and **`context/rules/`**.
4. Treat `Cursor Docs/inventories/` as the canonical place for generated manifests and inventories (including **`projects-index.md`**).
5. Use the workflow templates before asking Cursor to generate new documentation or reorganize assets.
6. **DAW templates (Studio One / Logic):** `Cursor Docs/workflows/daw-template-from-inventory.md` and `tools/daw-rig-generator/`.

## Recommended next project folders

```text
studio-os/
  .cursor/
    rules/
  docs/
    context/
    inventories/
    workflows/
    templates/
  assets/
    plugins/
    presets/
    manuals/
    backups/
  projects/
    songwriting/
    sound-design/
    rig-layouts/
```

## Scope boundary

This pack does **not** modify your binary assets. It is a context and rules layer only.
