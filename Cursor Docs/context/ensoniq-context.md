# Ensoniq Context

## What is present

### VFX-SD
- service manual PDF
- owner's manual PDF
- MIDI implementation specification PDF
- Gotek/USB formatting and model PDFs
- backup media folder with IMG/CFG assets
- library inventory workbook

### Mirage
- HFE backup media
- HXCSDFE configuration files
- USB backup zip

## Working assumptions
- These are archival and operational assets, not casual project files.
- Cursor must treat IMG, HFE, CFG, and backup ZIP files as **immutable source media** unless the user explicitly requests a copy or conversion workflow.
- Any rename, reindex, or folder cleanup should happen through manifests and mirrored working copies.

## Cursor behavior for Ensoniq tasks
- Never modify original backup media directly.
- Always propose a mirrored `working/` folder before conversion, renaming, or experiment.
- Prefer generating:
  - disk manifests
n  - library inventories
  - patch/category summaries
  - MIDI parameter maps
  - Gotek workflow notes
- If asked about SysEx, MIDI CC, disk structure, or backup plans, ground answers in the included manuals and inventories.

## Recommended future docs
- `docs/inventories/vfx-sd-disk-manifest.md`
- `docs/inventories/mirage-disk-manifest.md`
- `docs/workflows/gotek-workflow.md`
- `docs/workflows/ensoniq-working-copy-policy.md`
- `docs/templates/ensoniq-patch-capture-template.md`
