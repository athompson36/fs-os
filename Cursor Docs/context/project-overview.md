# Flyover Studio OS — Project Overview

## Mission
Build a single Cursor project that functions as the ultimate studio utility for Flyover Studios:

- organize manuals, presets, plugin inventories, and backup media
- assist with sound design and patch programming
- support songwriting, arrangement, and lyric development
- document hardware, signal flow, physical layout, and cabling
- standardize documentation so future projects remain searchable and stable

## Current source archive summary

### Plugin ecosystem
- Effects inventory rows: **191**
- Instrument inventory rows: **30**
- NI library rows: **105**
- Existing cleanup strategy present in markdown

### Hardware / synth ecosystems represented
- **Plinky** preset banks and custom wavetables
- **Ensoniq VFX-SD** service/manual/MIDI implementation documents and Gotek backup media
- **Ensoniq Mirage** HFE backup media and configuration files
- **HeadRush** model reference PDF
- **Zynthian V4** — open synth/groovebox (see `Zynthian/`, `Cursor Docs/context/zynthian-context.md`)
- **Joué Play** + **Pro Option** — MPE-capable controller with Keys, Piano, Drum, Guitar/strings, Audio overlays (see `Joue/`, `Cursor Docs/context/joue-play-context.md`)

### Notation and MIDI authoring
- **Guitar Pro 8** — primary tool for guitar, bass, keys, and **GM-mapped** drum parts; MIDI export for all instruments (see `Cursor Docs/context/guitar-pro-midi-context.md`, `Cursor Docs/inventories/software-inventory.md`).

### AI-Powered Systems
- **Music Intelligence** — audio cataloging, BPM/key/vibe analysis, controller mapping, Traktor integration, duplicate detection (see `tools/music-intelligence/`)
- **Artist Context System** — AI learning of artist sensibilities, preferences, and creative patterns (see `tools/artist-context/`, `Cursor Docs/context/artist-context-integration.md`)
- **Voice & Audio Interaction** — real-time voice conversation, performance analysis, microphone/output capture, personalized feedback (see `tools/voice-audio-interaction/`, `Cursor Docs/context/voice-audio-interaction-context.md`)

### Active creative projects (Cursor context)
Songwriting and production context for specific artists/releases lives under **`Projects/`** at the repo root. See **`Cursor Docs/inventories/projects-index.md`** for a row-per-project index and paths to each `*_cursor_context.md` file.

## Intended operating modes
1. **Librarian mode** — inventories, manifests, metadata cleanup, folder normalization
2. **Studio tech mode** — wiring plans, rack layouts, storage plans, backup plans
3. **Sound design mode** — patch notes, preset audits, parameter maps, sonic goals
4. **Songwriting mode** — idea capture, prompt packs, arrangement maps, lyric metaphors
5. **Session prep mode** — plugin/template suggestions, rig checklists, show prep docs

## Core working principles
- text metadata is the source of truth; binary assets are referenced, not rewritten
- preserve backups before renaming or moving anything
- every generated document should serve an operational purpose
- prefer manifests, inventories, and reusable templates over one-off notes
- document assumptions explicitly when information is incomplete

## Authoritative rules for AI agents

All binding policy for Cursor and other agents lives in **`Cursor Docs/context/rules.md`** and **`Cursor Docs/context/rules/`**. Agents must follow those documents and must not change them without **explicit owner approval** (see `rules/00-agent-mandate-and-change-control.md`). The `.cursor/rules/*.mdc` files are routing summaries that must stay aligned with the canonical rules after any approved update.
