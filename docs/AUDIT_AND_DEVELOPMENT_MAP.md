# Flyover Studio OS (`fs-os`) — Project Audit & Full Development Map

> **Audit Date:** 2026-12-29 · **Baseline:** `main` @ `3aab60e`  
> **Scope:** Full codebase, documentation, security, and workflow audit + phased architecture and development roadmap for integrating **`fs-maestro` MCP Server**, **NeuralMix Studio 2.8 & its plugin suite**, and the multi-tab **Flyover Studio OS Dashboard**.

---

## 1. Executive Summary & Ecosystem Discovery

**Flyover Studio OS (`fs-os`)** is a text-as-source-of-truth studio operating system (**57 Markdown documents**, **18 hardware items**, **13 software items**, **6 artist projects**, Python CLI utilities, and a 10-module AI agent rules system).

| Ecosystem Component | Source | Current State | `fs-os` Integration Status |
| :--- | :--- | :--- | :--- |
| **`fs-os` Core Docs & Rules** | Repo (`Cursor Docs/`) | Clean relative links, strict binary immutability & change-control rules | Canonical source of truth |
| **`fs-os` Dashboard** | `dashboard/` | Upgraded multi-tab Flask dashboard (`:5050`) with all 3 views (Studio Console, Mission Control, Visual Patchbay), MCP Hub, NeuralMix Matrix, Rig Builder, and hardened security | Implemented in v2 (`feat/dashboard-mcp-neuralmix`) |
| **CLI Utilities** | `tools/daw-rig-generator/`, `tools/traktor-library/` | Working Python CLIs (`731` LOC) | DAW Rig Generator wired into Dashboard + MCP; Traktor UI planned in Phase 3 |
| **NeuralMix Studio 2.8 + Plugins** | `FS-Tech/fs-neural-mix/neural-mix` | Flask `:5001` + Vite `:5173`, **17 native JUCE 8 plugins (34 VST3/AU bundles)**, **32 built-in DSP plugins**, WAM2, `NeuralMixPluginHost.app`, DMX/Video/Acoustics/Pro DJ, and `/api/mcp` | Context doc, 17-plugin inventory, and `:5001` MCP/REST bridge added |
| **`fs-maestro` MCP Server** | External (`TBD` repo/endpoint) | Not yet attached to `fs-os` workspace | First-class MCP registry slot + JSON-RPC 2.0 discovery client ready in `config/mcp-servers.example.json` & `dashboard/mcp_bridge.py` |
| **Sibling Flyover Tools** | GitHub `athompson36/*` | `fs-cos-vis`, `fs-sampler`, `AmbiIRverb` / `ambi-a_ir`, `MicroFreakEditor`, `VFXCtrl`, `gotek`, `m5-midi-chords` | Indexed in `software-inventory.md`; live bridges planned in Phase 5 |

> **Governance Note (`Rule 00`):** Canonical rule files under `Cursor Docs/context/rules/` and `.cursor/rules/*.mdc` were intentionally **not** modified without explicit owner approval. Proposed policy updates are listed in Phase 6 below.

---

## 2. Project Audit Findings & Resolution Status

### 2.1 Security & Hardening

| ID | Severity | Area | Finding | Resolution |
| :--- | :--- | :--- | :--- | :--- |
| **AUD-01** | **Critical** | `dashboard/app.py` (`/api/document`) | Path check only blocked `..` and leading `/`, allowing reads of `.secrets/license-keys.md` and symlink escapes (violating Rule `09`). | **Fixed in v2:** Allowlisted roots + `Path.resolve().is_relative_to(PROJECT_ROOT)` + explicit denylist for `.secrets/`, `.git/`, `.env*`, `*.key`, `*.pem`. |
| **AUD-02** | **High** | `dashboard/static/js/app.js` | Raw `marked.parse(content)` inserted directly into `innerHTML` without HTML sanitization (XSS risk in origin holding `localStorage` API keys). | **Fixed in v2:** Server-side HTML sanitizer + client-side native `Element.setHTML()` / sanitizer fallback. |
| **AUD-03** | **Medium** | `dashboard/app.py` | `app.run(debug=True)` enabled Werkzeug debugger unconditionally. | **Fixed in v2:** Defaults to `debug=False`; gated via `FS_OS_DEBUG=1`. |

### 2.2 Functional Bugs Fixed

| ID | Severity | Area | Finding | Resolution |
| :--- | :--- | :--- | :--- | :--- |
| **AUD-04** | **High** | `dashboard/templates/index.html` & `app.py` | 6 of 7 artist/song context links were broken due to hardcoded filename interpolation and JS `.replace(' ', '_')`. | **Fixed in v2:** `get_projects()` returns exact discovered `context_path` and `scratch_files` for every artist and song. |
| **AUD-05** | **High** | `dashboard/app.py` (`/api/chat`) | Concatenated all 57+ markdown files verbatim (`147,867` chars / ~37k tokens) on every chat turn with stale hardcoded models and no cache invalidation. | **Fixed in v2:** Compact studio index + live `mtime` invalidation + OpenAI/Anthropic/Gemini/Ollama providers + UI reload button. |
| **AUD-06** | **Medium** | `dashboard/templates/index.html` | Software cards lacked `data-search`, so Equipment search ignored software items. | **Fixed in v2:** Unified searchable Hardware + Software + Plugin filtering. |
| **AUD-07** | **Medium** | `dashboard/launch.sh` | Hardcoded macOS-only `open` command. | **Fixed in v2:** Cross-platform `open` / `xdg-open` / Python `webbrowser` + `dashboard/launch.ps1` for Windows. |

### 2.3 Structural & Ecosystem Debt Tracked

| ID | Category | Finding | Target Phase |
| :--- | :--- | :--- | :--- |
| **AUD-08** | Single Source of Truth | Hardware/MIDI duplicated across `hardware-inventory.md`, `midi-device-layout.md`, `hw_profiles.py`, and old static ASCII diagram. | Phase 1 (Validator live now; unified YAML schema next) |
| **AUD-09** | Plugin Catalog | 326 third-party plugins trapped in gitignored `.xlsx`; NeuralMix 17 JUCE + 32 built-in DSP previously absent. | **Partial in v2** (NeuralMix 17 JUCE + 32 DSP cataloged; `.xlsx` importer in Phase 1) |
| **AUD-10** | Tests & CI | Zero tests or CI previously; unused `mutagen` dependency in `dashboard/requirements.txt`. | **Fixed in v2** (`tests/test_dashboard.py` added; unused dep removed) |
| **AUD-11** | `TBD` Debt | `57+` `TBD` markers across hardware/software/workflows (27 in `hardware-inventory.md`, 20 in `zynthian-joue-midi-setup.md`). | Ongoing studio inventory fill-in |
| **AUD-12** | Repo Tree Alignment | `recommended-file-tree.md` uses lowercase `docs/` + `projects/` vs current `Cursor Docs/` + `Projects/`. | Keep documented; normalize only with explicit approval |
| **AUD-13** | Governance Rules | `Cursor Docs/context/rules/*` require explicit owner approval before editing. | Phase 6 |

---

## 3. Target Architecture — Bidirectional MCP Control Plane

```mermaid
flowchart TB
    subgraph Truth["Source of Truth (Git-Tracked Text & Schemas)"]
        DOCS["Cursor Docs/ (Rules, Context, Workflows)"]
        INV["Inventories (Hardware, Software, NeuralMix Plugins, Projects)"]
        MCPREG["config/mcp-servers.json (Non-secret registry)"]
    end

    subgraph Core["fs-os Dashboard & MCP Hub (Port 5050)"]
        API["REST API (Studio Data, Hardened Docs, Rig Gen, Chat)"]
        MCPHUB["MCP Bridge (fs-maestro JSON-RPC 2.0 + NeuralMix :5001 + Built-In fs-os Tools)"]
        VALID["Studio Integrity Validator"]
    end

    subgraph External["Connected Studio Services"]
        MAESTRO["fs-maestro MCP Server (stdio / Streamable HTTP — TBD schema)"]
        NMMCP["NeuralMix Studio 2.8 (:5001 /api/mcp + REST)"]
        NMPLUG["17 Native JUCE 8 VST3/AU + 32 Built-In DSP + PluginHost"]
        SIBLINGS["Future Bridges (fs-cos-vis, fs-sampler, CoreMIDI)"]
    end

    subgraph UI["Multi-Tab Dashboard UI"]
        TABS["Option A: Studio Console | Option B: Mission Control | Option C: Visual Patchbay | Plugins | MCP Hub | Equipment & MIDI | Projects & Docs"]
    end

    Truth --> Core
    UI <--> API
    API --> MCPHUB
    API --> VALID
    MCPHUB <--> MAESTRO
    MCPHUB <--> NMMCP
    NMMCP --- NMPLUG
    MCPHUB -.-> SIBLINGS
```

---

## 4. Full Phased Development Map

### Phase 0 — Hardening, Bug Fixes & Test Baseline *(Completed in `feat/dashboard-mcp-neuralmix`)*
- [x] Lock down `/api/document` against `.secrets/` and path traversal (`AUD-01`).
- [x] Add server-side + client-side HTML sanitization (`AUD-02`).
- [x] Disable Flask `debug=True` by default (`AUD-03`).
- [x] Fix all 6 artist + song context links (`AUD-04`).
- [x] Replace 37k-token raw system prompt dump with lean index + `mtime` cache invalidation + multi-provider support (`AUD-05`).
- [x] Fix cross-platform `launch.sh` + add `launch.ps1` (`AUD-07`).
- [x] Add automated `pytest` verification suite (`tests/test_dashboard.py`) and built-in studio integrity validator (`AUD-10`).

### Phase 1 — Unified Data Model & Complete Plugin Catalog *(In Progress)*
- [x] Catalog all **17 Native JUCE 8 NeuralMix plugins (34 VST3/AU bundles)** + **32 Built-In DSP plugins** in `Cursor Docs/inventories/neuralmix-plugins.md`.
- [x] Add `Cursor Docs/context/neuralmix-context.md`, `Cursor Docs/context/fs-maestro-context.md`, and update `Cursor Docs/inventories/software-inventory.md`.
- [ ] Add read-only `.xlsx` importer (`tools/plugin-catalog/import_xlsx.py`) to export `FS_Complete_Plugin_Inventory_PreCleanup.xlsx` (191 FX, 30 Inst, 105 NI) into queryable JSON without modifying the immutable workbook.
- [ ] Unify `tools/daw-rig-generator/hw_profiles.py` with a single validated hardware/MIDI schema synced to `hardware-inventory.md` and `midi-device-layout.md`.

### Phase 2 — MCP Federation (`fs-maestro` + NeuralMix + `fs-os-mcp`) *(Scaffolded & Ready)*
- [x] Add declarative non-secret MCP registry (`config/mcp-servers.example.json`) and live `dashboard/mcp_bridge.py` supporting NeuralMix `:5001/api/mcp`, JSON-RPC 2.0 HTTP MCP (`fs-maestro`), and built-in `fs-os` studio tools with `dry_run` safety gating.
- [ ] Attach `fs-maestro` repository / endpoint to lock exact tool schemas, auth headers (via env/keychain), and pinned studio workflows.
- [ ] Add standalone `mcp_server/fs_os_mcp.py` (`stdio` + Streamable HTTP via official Python `mcp` SDK) so Cursor, Claude, and `fs-maestro` can query `fs-os` directly.
- [ ] Upgrade backend to async ASGI (`FastAPI` / `Quart`) when persistent streaming SSE / stdio MCP subprocess sessions are added.

### Phase 3 — Deep Plugin, DAW & Traktor Workflows *(Partially Live)*
- [x] Wire `tools/daw-rig-generator/` preview into the Dashboard Mission Control & MCP Hub.
- [ ] Add NeuralMix `.dawproject` / session scaffold export target to `tools/daw-rig-generator/`.
- [ ] Add macOS/Windows VST3 & AU bundle presence scanner comparing installed bundles against NeuralMix's 17-plugin JUCE manifest (`NMCS`–`NMDR`).
- [ ] Wire `tools/traktor-library/traktor_tool.py` read-only views (catalog browser, BPM/key/vibe filters, duplicate review queue, `.nml` parity with NeuralMix DJ Studio) into the Dashboard.

### Phase 4 — Next-Generation Multi-Tab Dashboard *(Live in `feat/dashboard-mcp-neuralmix`)*
- [x] Ship all 3 architectural options as dedicated switchable tabs in the live dashboard:
  - **Studio Console (Option A)** — rack/console overview, operating mode selector, live MCP status ribbon.
  - **Mission Control (Option B)** — NeuralMix-aligned grouped nav, `⌘K` universal command bar, bento workspace, live DAW Rig Builder, Studio Integrity Monitor.
  - **Visual Patchbay (Option C)** — interactive SVG 3-layer studio & MCP topology with live right-hand Node Inspector Drawer.
- [x] Ship dedicated tabs for **NeuralMix & Plugins**, **MCP & Maestro Hub**, **Equipment & MIDI**, and **Projects & Documents**, plus native `<dialog>` Settings & Document Viewer and slide-out Studio Assistant.
- [ ] Add SSE streaming responses and automatic multi-step MCP tool calling inside the Studio Assistant.

### Phase 5 — Ecosystem Bridges & Hardware Telemetry *(Planned)*
- [ ] Optional live USB/CoreMIDI presence detection for `HW-001`–`HW-018`.
- [ ] Live bridges to sibling FS-Tech apps: `fs-cos-vis` (DMX/visuals), `fs-sampler` (PadSmith kits), `MicroFreakEditor`, `VFXCtrl`, `gotek`.
- [ ] PIN-gated LAN tablet mode for tracking room / FOH iPad control.

### Phase 6 — Governance & Canonical Rules Sync *(Requires Explicit Owner Approval)*
Per `Cursor Docs/context/rules/00-agent-mandate-and-change-control.md`, propose exact diffs and wait for explicit approval before updating:
- [ ] `Cursor Docs/context/rules/01-studio-core-safety-and-documentation.md` (add `config/`, `docs/`, NeuralMix/FS-Maestro boundaries).
- [ ] `Cursor Docs/context/rules/03-librarian-inventories-and-plugins.md` (add NeuralMix plugin suite & Phase 10 readiness schema).
- [ ] `Cursor Docs/context/rules/05-sound-design.md` (add NeuralMix 17 JUCE suite, `NeuralPlinky` ↔ Plinky, `NeuralDrummer` GM).
- [ ] `Cursor Docs/context/rules/08-workflows-templates-and-dashboard.md` (document MCP federation & multi-tab dashboard v2).
- [ ] `Cursor Docs/context/rules/09-secrets-licensing-and-git-policy.md` (document MCP auth token storage policy).
- [ ] Mirror approved updates to `.cursor/rules/*.mdc`.
