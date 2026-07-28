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
| **Dashboard** | Optional local **Flyover Studio OS Dashboard** (`dashboard/`)—a browser UI for stats, equipment, MIDI map, project links, document viewing, and an assistant fed from the same context (API key in the browser only). |
| **DAW templates** | **`tools/daw-rig-generator/`** — pick **`HW-xxx`** gear in YAML → Markdown checklists + optional named-track MIDI file for **Studio One** and **Logic Pro** (you save the template inside the DAW). See `Cursor Docs/workflows/daw-template-from-inventory.md`. |

## Repository layout (short)

- **`Cursor Docs/`** — `context/`, `inventories/`, `workflows/`, `templates/`, and **`context/rules/`** (authoritative policy).
- **`.cursor/rules/`** — Cursor-facing rule files that point at the canonical rules above.
- **`Projects/`** — Active music work (e.g. ALLORE, Flyover States) with `*_cursor_context.md` and song-level context where you add it.
- **Hardware / vendor folders** — `Plinky/`, `Ensoniq/`, `Headrush/`, `Zynthian/`, `Joue/`, `FS-Plugin-List/`, etc., as your on-disk library of assets (many binaries intentionally gitignored).
- **`dashboard/`** — Local web app; run `./dashboard/launch.sh` (serves on **port 5050** by default on macOS).

## Where to read next

- **Pack orientation:** `Cursor Docs/README.md`
- **Mission and archive summary:** `Cursor Docs/context/project-overview.md`
- **Binding agent policy:** `Cursor Docs/context/rules.md`
- **MIDI:** `Cursor Docs/context/midi-device-layout.md`

---

*Flyover Studio OS: one place for how the studio thinks, not a replacement for the music.*

## Music Intelligence (Traktor Lab)

`tools/music-intelligence/` is the long-term application layer for music library intelligence. Current MVP implementation in `tools/traktor-library/` provides safe Traktor backups, dynamic BPM/key/vibe analysis, loop-candidate detection, mix recommendations, duplicate reports, tempo-map plans, and an S2 MK1 controller-mapping specification.

**Architecture:** `Cursor Docs/architecture/music-intelligence-architecture.md`  
**Roadmap:** `Cursor Docs/roadmaps/music-intelligence-roadmap.md`  
**Feature Status:** `Cursor Docs/roadmaps/feature-status.json`  
**Package README:** `tools/music-intelligence/README.md`  
**MVP Tool README:** `tools/traktor-library/README.md`

**Workflows:**
- **Duplicate Review:** `Cursor Docs/workflows/duplicate-review-and-quarantine.md`
- **Controller Mapping:** `Cursor Docs/workflows/controller-mapping-studio.md`
