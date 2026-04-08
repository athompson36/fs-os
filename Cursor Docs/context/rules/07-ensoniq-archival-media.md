# 07 — Ensoniq archival media

## Immutable media policy

- **IMG, HFE, CFG**, and backup **ZIP** files are **immutable source media**. Do not modify originals directly.
- Renames, reindexing, or folder cleanup go through **manifests** and **mirrored working copies**, not destructive edits to archives.
- Propose a **`working/`** folder before conversion, renaming, or experiments on derived copies.

## VFX-SD assets

- **Location:** `Ensoniq/ensoniq-vfx-sd/`  
- Typical contents: service manual PDF, owner’s manual PDF, MIDI implementation PDF, Gotek documentation, library inventory spreadsheet (on disk; may be gitignored by type).  
- **Backup media:** `VFX-SD Backup/` — HFE collections, OS/library images, Gotek configs as present on disk.

## Mirage assets

- **Location:** `Ensoniq/ensoniq-mirage/mirage-backup/`  
- Typical contents: HFE images, HXCSDFE.CFG, USB backup ZIP.

## What agents should generate

- Disk manifests (index HFE/IMG with categories)  
- Library inventories (patch/category summaries)  
- MIDI parameter maps  
- Gotek workflow notes  
- Working-copy setup plans  

## What agents must never do

- Modify or overwrite **HFE, IMG, CFG, ZIP** originals  
- Guess disk contents — use **`TBD`**  
- Merge or flatten backup trees without **explicit** user approval  

## MIDI to hardware

- VFX-SD via **Roland UM-1** and channel plan: see **`Cursor Docs/context/midi-device-layout.md`** and **`Cursor Docs/context/ensoniq-context.md`**.
