# Template — per-song instrument scratch pads

Use this pattern for **every new song folder** under `Projects/`. Markdown is the **scratch**; **Guitar Pro 8** is the **master score** once direction is locked (`Cursor Docs/context/guitar-pro-midi-context.md`).

## Folder layout

```text
Projects/<Artist>/<Song Title>/
  <SONG>_musical_context.md     ← full brief (optional but recommended)
  scratch/
    README.md                   ← links + convention
    <SONG>_scratch_drums.md     ← Maschine 16-step grids (required for beat-driven songs)
    <SONG>_scratch_bass.md
    <SONG>_scratch_guitar.md
    ... add keys, vocals, samples as needed
```

## File naming

- Prefix with **song slug** in `SCREAMING_SNAKE` or `Title_Case` — stay consistent per artist.
- Word `scratch` in the filename distinguishes from `musical_context` and future `.gp`.

## Drums — Maschine alignment

- **16 columns** = **16th notes**, **one bar** of 4/4 (matches Maschine Pattern **Step** length in default 1-bar view).
- **One row** = one **sound** in the Group (same mental model as **Pattern Editor** lanes, top-to-bottom order = your choice — document pad names in the scratch file).
- **Swing** is applied in Maschine (Groove / swing / humanize) — state the % in the scratch header; ASCII grid is **straight** 16ths.
- Optional: duplicate blocks for **Bar 2–8** or use Maschine **pattern length** 8/16 bars and extend columns (add a second line of step numbers 17–32, etc.).

## Minimum instruments (pop/hip-hop band context)

1. **Drums** — Maschine grid scratch  
2. **Bass** — rhythm + root/fill ideas  
3. **Guitar** (or keys) — voicings / strum / motif  

Add **vocals**, **keys**, **FX** scratches when the song needs them.

## When to move to Guitar Pro

- Section grooves **agreed**
- Chord loops **frozen** (or versions A/B named)
- Drum patterns **copied** from scratch into Maschine / GP with correct swing

Then: create `.gp` under e.g. `scores/`, export `.mid` per `Cursor Docs/workflows/guitar-pro-8-midi-export.md`.

## Example reference implementation

- `Projects/ALLORE/Let Me Vibe/scratch/`
