# Flyover Studio OS

**Flyover Studio OS** is a single repository that acts as the operating layer for **Flyover Studios**—a working music studio. It is not a DAW or a plugin; it is the **documentation, rules, inventories, and workflows** that sit alongside your real gear and software so you (and AI assistants) can stay organized, consistent, and safe with large archives of presets, backups, and creative work.

## Big picture

The project treats **text** (markdown manifests, inventories, context files, templates) as the **source of truth**. **Binary media**—firmware, disk images, PDF manuals, spreadsheets, audio exports—is **referenced and protected**, not casually renamed or rewritten. Cursor rules and an explicit **`Cursor Docs/context/rules/`** tree define how agents should behave, including when they must stop and ask before touching policy or immutable files.

Everything funnels through a few ideas:

- **Know what you own** (hardware, software, plugins, projects).
- **Know how things connect** (MIDI layout, cabling and layout goals, signal flow).
- **Know how work gets done** (workflows for manifests, Guitar Pro export, Zynthian/Joué setup, project intake).
- **Keep creative context close** (`Projects/` with per-artist and per-song markdown).

## What it can do for you

| Capability | What it means in practice |
|------------|---------------------------|
| **Studio memory** | Context files for Plinky, Ensoniq, HeadRush, Zynthian, Joué, plugins, Guitar Pro/MIDI, hardware layout, and MIDI routing—searchable and versioned with the repo. |
| **Inventories** | Structured lists: equipment, software, projects index, scan summaries—single-row-per-item discipline where it matters. |
| **Operating modes** | Five modes—**Librarian**, **Studio Tech**, **Sound Design**, **Songwriting**, **Session Prep**—so tasks get the right kind of help (from manifests to lyrics to rig checklists). |
| **Songwriting + notation** | Guitar Pro 8 as the canonical tab/score tool; GM drums; MIDI export workflows; optional per-song **scratch** markdown (e.g. Maschine-style drum grids) before moving parts into GP. |
| **MIDI policy** | A documented studio-wide channel map and physical topology (USB vs DIN), aligned with Maschine, Studio One, Beatstep Pro → Zynthian, Quantum → HeadRush, UM-1 ↔ VFX-SD, etc. |
| **Safety** | Clear rules for **immutable** archives (Ensoniq disks, preset UF2s, PDFs, keys in `.secrets/`) and for proposing reorganizations with rollback in mind. |
| **Agent rules** | **`Cursor Docs/context/rules.md`** plus modular rules under **`Cursor Docs/context/rules/`**; agents are instructed to **follow** them and **not change** them without your explicit approval. |
| **Dashboard (v2)** | Local **Flyover Studio OS Dashboard** (`dashboard/`) with all 3 workspace views in separate tabs (**Studio Console**, **Mission Control**, **Visual Patchbay**), plus **NeuralMix & Plugins**, **MCP & Maestro Hub**, **Equipment & MIDI**, **Projects & Documents**, live DAW Rig Builder, and a hardened Studio Assistant (API keys stay in the browser only). |
| **MCP & NeuralMix** | Non-secret MCP registry (`config/mcp-servers.example.json`) bridging **`fs-maestro` MCP**, **NeuralMix Studio 2.8** (`:5001/api/mcp` + 17 native JUCE 8 VST3/AU plugins + 32 built-in DSP), and built-in **`fs-os`** studio tools (`audit_studio_integrity`, `query_plugins`, `get_midi_route`, `generate_daw_rig`). |
| **DAW templates** | **`tools/daw-rig-generator/`** — pick **`HW-xxx`** gear in YAML (or directly inside the Dashboard) → Markdown checklists + optional named-track MIDI file for **Studio One** and **Logic Pro** (you save the template inside the DAW). See `Cursor Docs/workflows/daw-template-from-inventory.md`. |

## Repository layout (short)

- **`Cursor Docs/`** — `context/` (incl. `neuralmix-context.md`, `fs-maestro-context.md`), `inventories/` (incl. `neuralmix-plugins.md`), `workflows/`, `templates/`, and **`context/rules/`** (authoritative policy).
- **`.cursor/rules/`** — Cursor-facing rule files that point at the canonical rules above.
- **`Projects/`** — Active music work (e.g. ALLORE, Flyover States) with `*_cursor_context.md` and song-level context where you add it.
- **`docs/`** — Project audit & full phased development map (`docs/AUDIT_AND_DEVELOPMENT_MAP.md`).
- **`config/`** — Non-secret MCP server registry template (`config/mcp-servers.example.json`).
- **Hardware / vendor folders** — `Plinky/`, `Ensoniq/`, `Headrush/`, `Zynthian/`, `Joue/`, `FS-Plugin-List/`, etc., as your on-disk library of assets (many binaries intentionally gitignored).
- **`dashboard/`** — Local multi-tab web app; run `./dashboard/launch.sh` (macOS/Linux) or `./dashboard/launch.ps1` (Windows) — serves on **port 5050** by default.
- **`tests/`** — Automated `pytest` verification suite (`tests/test_dashboard.py`).

## Where to read next

- **Audit & Development Map:** `docs/AUDIT_AND_DEVELOPMENT_MAP.md`
- **NeuralMix Studio 2.8 & Plugins:** `Cursor Docs/context/neuralmix-context.md` · `Cursor Docs/inventories/neuralmix-plugins.md`
- **`fs-maestro` MCP Integration:** `Cursor Docs/context/fs-maestro-context.md` · `config/mcp-servers.example.json`
- **Pack orientation:** `Cursor Docs/README.md`
- **Mission and archive summary:** `Cursor Docs/context/project-overview.md`
- **Binding agent policy:** `Cursor Docs/context/rules.md`
- **MIDI:** `Cursor Docs/context/midi-device-layout.md`

---

*Flyover Studio OS: one place for how the studio thinks, not a replacement for the music.*

## Traktor library and archive tools

`tools/traktor-library/` provides safe Traktor backups, dynamic BPM/key/vibe analysis, loop-candidate detection, mix recommendations, duplicate reports, tempo-map plans, and an S2 MK1 controller-mapping specification. See `tools/traktor-library/README.md`.

