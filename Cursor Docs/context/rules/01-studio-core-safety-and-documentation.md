# 01 — Studio core: safety and documentation

## Project identity

Flyover Studio OS is Flyover Studios’ **studio operating system** — a single Cursor project that manages presets, manuals, plugin inventories, backup media, hardware documentation, and songwriting for a working music studio.

## Safety principles (non-negotiable)

- **Binary assets** (UF2, HFE, IMG, ZIP, XLSX, PDF, and similar) are **immutable source media**. Never modify, rename, or move them without **explicit user approval** and a **documented backup plan**.
- **Text metadata** (markdown manifests, inventories, templates) is the **source of truth** for organization. Binary assets are **referenced**, never rewritten by automation.
- Any **reorganization plan** must include: objective, files touched, whether binaries are read-only, output docs to generate, and a **rollback path**.
- **Preserve backups** before renaming or moving anything substantive.

## Documentation standards

- Every generated document must serve an **operational** purpose — no filler.
- Prefer **manifests, inventories, and reusable templates** over one-off notes.
- Document assumptions explicitly when information is incomplete — use **`TBD`** rather than guessing.
- Use **single-row-per-item** logic in inventories unless a template defines otherwise.

## Key project locations (map)

| Area | Path | Role |
|------|------|------|
| Context | `Cursor Docs/context/` | Domain context (overview, plugins, hardware, MIDI, devices) |
| **Rules** | `Cursor Docs/context/rules.md`, `Cursor Docs/context/rules/` | **Authoritative agent policy** |
| Workflows | `Cursor Docs/workflows/` | Step-by-step procedures |
| Templates | `Cursor Docs/templates/` | Reusable blanks (song map, signal flow, scratch pads, Plinky notes) |
| Inventories | `Cursor Docs/inventories/` | Hardware, software, projects index, scan summaries |
| Projects | `Projects/` | Active music work; `*_cursor_context.md` per artist/project |
| Ensoniq | `Ensoniq/` | VFX-SD / Mirage manuals and backup media |
| Plinky | `Plinky/` | UF2 preset packs and wavetable folders |
| Headrush | `Headrush/` | Model PDF, spreadsheets |
| Zynthian | `Zynthian/` | Links + README |
| Joue | `Joue/` | Play guide PDF + README |
| Plugins | `FS-Plugin-List/` | Cleanup strategy markdown (+ workbook on disk, not in git) |
| Dashboard | `dashboard/` | Local Flyover Studio OS Dashboard (Flask) |
| Secrets | `.secrets/` | License keys only; gitignored and cursorignored |
