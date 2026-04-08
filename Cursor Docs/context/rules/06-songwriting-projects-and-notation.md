# 06 — Songwriting, projects, and notation

## Voice preservation

- Preserve the user’s **tone, imagery, and emotional intent**. Do not flatten idiosyncrasy into generic phrasing.
- Separate **drafting help** (exploratory, many options) from **final lyric** work (precise, committed).
- **Never rewrite a line** without showing the **original** alongside the revision.

## Generating options

- Vary meaningfully across **structure, tone, imagery, rhythm, syllable count**.
- Offer **at least three** distinct directions, not three minor tweaks.
- Label intent (e.g. “more intimate,” “more anthemic,” “stranger”).

## Songwriting activity types

1. **Seed expansion** — from riff, title, line, mood; grow without locking shape too early.  
2. **Arrangement drafting** — energy arc, sections; use **`Cursor Docs/templates/song-map-template.md`**.  
3. **Instrumentation** — tie to real studio tools (Plinky, HeadRush, Zynthian, Joué, plugins, hardware).  
4. **Patch pairing** — textures ↔ intent; cite real packs/chains where possible.  
5. **Lyric iteration** — alternate lenses without losing the spark.

## Production integration

- When useful, add **tempo, key, suggested chain, patch starting point, arrangement density**.
- Reference **installed** plugins and **available** hardware, not generic placeholders.

## Notation and MIDI (Guitar Pro 8)

- **Canonical authoring:** **Guitar Pro 8** for guitar, bass, keys, and **GM-mapped** drums.
- **Docs:** `Cursor Docs/context/guitar-pro-midi-context.md`, **SW-001** in `software-inventory.md`.
- **Drums:** GM mapping in GP; channel **10** is conventional for GM playback — remap at import if the target uses another channel.
- **MIDI export:** `Cursor Docs/workflows/guitar-pro-8-midi-export.md` — multitrack or solo/mute for per-instrument `.mid`.
- Cursor **does not replace** GP for engraving; give chord / rhythm / **GM drum note** guidance when helping transcribe or arrange.

## Projects folder

- **Index:** `Cursor Docs/inventories/projects-index.md`.
- **Per-artist context:** `Projects/<Artist>/*_cursor_context.md` (naming may vary slightly — discover on disk).
- **Per-song context:** e.g. `LET_ME_VIBE_musical_context.md` under song folders.
- **Scratch pads (pre-GP):** `scratch/` under a song folder — one Markdown per instrument; drums use **16-step Maschine-style** grids per **`Cursor Docs/templates/project-instrument-scratch-pads.md`**.
- Prefer future **`scores/`** / **`tablature/`** under projects for `.gp` and `.mid` per `guitar-pro-midi-context.md` naming guidance.
