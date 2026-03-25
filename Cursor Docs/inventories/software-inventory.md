# Software inventory — Flyover Studio OS

Single-row-per-item inventory for **production-critical applications** (notation, scoring, MIDI authoring). Expand as licenses and tools are added.

| ID | Vendor | Product | Version | Role | License / machine | Notes | Status |
|----|--------|---------|---------|------|-------------------|-------|--------|
| SW-001 | Arobas Music | **Guitar Pro** | **8** | Primary **tab + score** authoring; **MIDI export** for guitar, bass, keys, and **GM drum** parts | **Key:** `.secrets/license-keys.md` (gitignored) | Canonical context: `Cursor Docs/context/guitar-pro-midi-context.md`; export workflow: `Cursor Docs/workflows/guitar-pro-8-midi-export.md`; storage policy: `Cursor Docs/inventories/license-keys-storage.md` | Active |

## Related files

- Store **source** scores next to each project (e.g. under `Projects/<project>/scores/` or `Projects/<project>/tablature/`) — path convention `TBD` until standardized.
- **Exports:** `.mid` (MIDI), optional `.pdf` (print), optional `.gp` / package — treat **source** `.gp` as project truth; regenerate MIDI after edits.
