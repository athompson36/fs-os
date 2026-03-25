# Guitar Pro 8 — notation, tab, and MIDI (Flyover Studio OS)

## Canonical choice
- **Guitar Pro 8** is the **authoritative** application for **guitar, bass, keys, and drum** parts as **tab + standard notation** where applicable.
- **Drums** follow **General MIDI (GM)** mapping for pitch ↔ kit piece, so exported `.mid` files play correctly in GM drum engines (DAW, Zynthian, hardware sound modules, etc.).

## Goals
1. **Readable parts** for humans (TAB + notation in GP).
2. **Reusable machine parts** via **MIDI files** — any instrument track should be exportable as MIDI for use in Studio One, Zynthian, samplers, or further editing.

## Drum convention (GM)
- Build drum tracks in GP using a **percussion / drum** track type and **GM-compatible** note assignments (kick, snare, hats, toms, cymbals per GM percussion map).
- **MIDI channel:** For GM-compatible playback, drums are conventionally on **channel 10** (many devices expect this for kit presets). If a target needs a different channel (e.g. Zynthian chain on ch 3), **re-map in the DAW or hardware** after import — keep GP’s **note numbers** GM-correct so kit pieces stay consistent.
- Document any **non-GM** exceptions per song in the project folder (`TBD` until locked).

## MIDI export (summary)
- Full procedure: **`Cursor Docs/workflows/guitar-pro-8-midi-export.md`**.
- Typical pattern: **Export → MIDI** from Guitar Pro 8 → multitrack **Type 1** `.mid` (one MIDI track per GP instrument track). **Solo** unwanted tracks before export if you need a **single-instrument** `.mid`; otherwise export the full score and **split or mute** tracks in the destination DAW.

## File naming (suggested)
- Source: `SongName_v##.gp` (or current GP extension in use).
- Exported MIDI: `SongName_full_v##.mid` or `SongName_gtr_v##.mid` / `SongName_drums_v##.mid` when exporting per-part files.

## Cursor / AI limitations
- Cursor does **not** replace Guitar Pro for engraving. Use GP for final layout; use this repo for **context, chord charts, lyrics, and file references**.
- When suggesting parts, prefer **descriptions + chord names + rhythm hints** that the user (or a transcriber) can enter in GP; offer **GM drum note** hints when relevant.

## Cross-links
- Software row: `Cursor Docs/inventories/software-inventory.md` (**SW-001**).
- Workflow: `Cursor Docs/workflows/guitar-pro-8-midi-export.md`.
