# 08 — Workflows, templates, and dashboard

## Workflows (procedural — follow when task matches)

| Workflow | Path | Use when |
|----------|------|----------|
| Asset manifest | `Cursor Docs/workflows/asset-manifest-workflow.md` | Cataloging assets, manifests |
| Studio project intake | `Cursor Docs/workflows/studio-project-intake.md` | New folder under `Projects/` |
| Guitar Pro → MIDI | `Cursor Docs/workflows/guitar-pro-8-midi-export.md` | Exporting `.mid` from GP8 |
| Zynthian + Joué MIDI | `Cursor Docs/workflows/zynthian-joue-midi-setup.md` | Per-chain MIDI for overlays + BSP |
| DAW templates (S1 / Logic) | `Cursor Docs/workflows/daw-template-from-inventory.md` | Rig YAML → setup markdown + optional MIDI skeleton → save template in DAW |

## Templates (reuse, don’t reinvent)

| Template | Path |
|----------|------|
| Signal flow | `Cursor Docs/templates/signal-flow-template.md` |
| Song map | `Cursor Docs/templates/song-map-template.md` |
| Plinky patch notes | `Cursor Docs/templates/plinky-patch-note-template.md` |
| Instrument scratch pads | `Cursor Docs/templates/project-instrument-scratch-pads.md` |

## DAW rig generator (`tools/daw-rig-generator/`)

- **Purpose:** Select **`HW-xxx`** IDs from `hardware-inventory.md` → generate **Studio One** and **Logic Pro** **setup Markdown** plus optional **`-tracks.mid`** (named empty tracks).
- **Does not** write proprietary `.songtemplate` / Logic bundle files; final **Save as Template** happens in the DAW.
- **Profiles / channels** live in `tools/daw-rig-generator/hw_profiles.py` and must stay aligned with `midi-device-layout.md`.

## Flyover Studio OS Dashboard (`dashboard/`)

- **Purpose:** Local **Flask** web UI: stats, equipment, MIDI map, projects, document viewer, optional LLM chat fed from repo markdown.
- **Launch:** `dashboard/launch.sh` (creates `.venv`, installs deps, opens browser — default port **5050**; avoid **5000** on macOS due to AirPlay).
- **Agent rules:**
  - Treat dashboard code as **product code** for this repo: change only when the user asks for dashboard features or fixes.
  - **Do not** embed secrets in dashboard source; API keys stay **client-side** (browser storage) as designed.
  - When updating **studio policy**, update **canonical rules** under `Cursor Docs/context/rules/` first (with approval), not only the dashboard’s loaded context — the dashboard reads live files from disk at runtime for chat context.

## Feature coverage checklist (for agents)

When answering “how do we…?” questions, check the relevant **workflow** + **rules module** + **context file** before improvising:

- Inventories → `03`, `hardware-inventory.md`, `software-inventory.md`  
- MIDI → `04`, `midi-device-layout.md`  
- Notation → `06`, `guitar-pro-midi-context.md`  
- Plugins → `03`, `plugin-ecosystem.md`, `FS-Plugin-List/`  
- Ensoniq → `07`, `ensoniq-context.md`  
