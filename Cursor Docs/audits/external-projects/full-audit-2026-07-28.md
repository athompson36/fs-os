# External Projects — Full Audit (2026-07-28)

## Scope

Source-level audit of 11 uploaded repositories plus 3 FS-OS core modules. Estimates weigh **implemented code vs stated goals**, not doc optimism.

**Source trees:** `/uploads/extracted/` (uploaded zips)  
**Status data:** `Cursor Docs/inventories/module-status.json`  
**Dashboard:** Modules page (color-coded meters → per-module roadmaps)

---

## Scoreboard

| Module | Code % | Docs % | FS-OS Integration % | Maturity | Docs | Context | Tests |
|--------|--------|--------|---------------------|----------|------|---------|-------|
| m5-midi-chords | 88 | 90 | 62 | late-beta | partial | current | present |
| hue-dmx | 82 | 78 | 62 | beta | partial | stale | present |
| ambi-a_ir | 82 | 78 | 60 | late-beta | partial | stale | present |
| fs-cos-vis | 80 | 92 | 86 | late-beta | current | partial | present |
| AmbiIRverb | 72 | 55 | 50 | early | stale | stale | missing |
| gateway-synth | 68 | 55 | 28 | beta | stale | stale | missing |
| Music Intelligence | 85 | 88 | 90 | beta | current | current | present |
| Artist Context | 80 | 85 | 75 | beta | current | current | minimal |
| Voice & Audio | 70 | 90 | 40 | early | current | current | missing |
| neural-mix | 58 | 70 | 55 | beta | stale | missing | minimal |
| fs-sampler | 58 | 45 | 35 | early | stale | partial | present |
| MicroFreakEditor | 52 | 70 | 42 | early | partial | partial | missing |
| ambi-ir-lite | 38 | 15 | 25 | early | missing | missing | missing |
| fs-dmx-pro | 22 | 48 | 28 | early | stale | missing | minimal |

**Averages (11 external):** Code **64%** · Docs **63%** · Integration **48%**

---

## Findings by Project

### hue-dmx — Code 82% · Integration 62%
Mac spatial-lighting MVP largely implemented (~8.7k non-test Swift LOC). Hue DTLS, Art-Net/sACN, floor-plan editor, live session, LAN RPC exist. Gaps: hardware field smoke, README/context still say "starter", MIDI/OSC not in MVP.

### fs-cos-vis — Code 80% · Integration 86%
Late-stage beta (~24.7k Swift + Metal). Strongest docs + 234 unit tests. Highest FS-OS integration readiness (HTTP/WS/OSC/MIDI + Art-Net/sACN). Remaining: production Gates 3–5, Show Director M5–M8.

### fs-dmx-pro — Code 22% · Integration 28%
Infrastructure-heavy early project. Docker/monitoring solid; Flask API surface large but DMX is in-memory only. AI/audio are health stubs; no frontend. Progress docs contradict each other. **Do not treat as beta.**

### m5-midi-chords — Code 88% · Integration 62%
Most complete firmware (~15k LOC, 43/43 native tests, firmware.bin). Hardware E2E unsigned; Ableton Link stub; polish open. Best MIDI hardware candidate for FS-OS wrap under `tools/midi-devices/`.

### MicroFreakEditor — Code 52% · Integration 42%
Real ~1.6k LOC CC editor; Seq clock, SysEx, tests missing. FS-OS prior plan assumed Python/WebMIDI — **wrong stack** (Swift). Align plan to native app + MIDI bridge.

### gateway-synth — Code 68% · Integration 28%
Phase 1–2 (engine + Qt app) done; Phase 3 VST3 not started. CONTEXT.md stale. Not previously listed in FS-OS integration roadmap — **now added**.

### fs-sampler — Code 58% · Integration 35%
Core library well past scaffold (~5.4k LOC + 33 tests); GUI uses fake audio I/O; melodic chop missing. README falsely claims planning scaffold. Not previously in FS-OS roadmap — **now added**.

### neural-mix — Code 58% · Integration 55%
Large working analysis UI (~95k LOC, real stem/structure paths). FINAL_STATUS overclaims; duplicated frontend; stub pages. Integrate via REST + MCP, not as Electron rewrite.

### ambi-ir-lite — Code 38% · Integration 25%
Skeleton: empty docs, no live capture I/O. Prefer **ambi-a_ir** as primary IR capture path; keep lite as library subset or deprecate.

### AmbiIRverb — Code 72% · Integration 50%
Docs underclaim: engines, convolution, presets, IR load are implemented. No real tests; v1.1/Atmos open. Also embedded under ambi-a_ir Plugins/.

### ambi-a_ir — Code 82% · Integration 60%
Most mature spatial IR app; dual trees (root vs ios/) confuse status. Hardware validation + tree consolidation needed. Primary ambisonic IR → AmbiIRverb path.

---

## Documentation / Context Hygiene TODO

| Priority | Project | Action |
|----------|---------|--------|
| P0 | fs-dmx-pro | Rewrite progress docs; add root README + .cursor context |
| P0 | ambi-ir-lite | Fill empty docs or mark archived in favor of ambi-a_ir |
| P0 | AmbiIRverb | Rewrite CURRENT_STATE.md to match code |
| P1 | hue-dmx | Refresh README + .cursor rules (remove "starter") |
| P1 | gateway-synth | Refresh CONTEXT.md + IMPLEMENTATION_PLAN header |
| P1 | fs-sampler | Rewrite README/COMPLETE_DEV_ROADMAP to match code |
| P1 | neural-mix | Align FINAL_STATUS; add .cursor context |
| P2 | MicroFreakEditor | Sync ROADMAP.md with FEATURES.md; add tests |
| P2 | ambi-a_ir | Consolidate dual trees in status docs |
| P2 | fs-cos-vis | Refresh .cursor/context.md for Show Director |

---

## FS-OS Integration Priority (revised)

1. **fs-cos-vis** (86% ready) — control plane already exists  
2. **Music Intelligence / Artist Context** — already in-repo  
3. **m5-midi-chords** + **hue-dmx** (62%) — MIDI/lighting bridges  
4. **ambi-a_ir** → **AmbiIRverb** — IR capture → plugin  
5. **neural-mix** — REST/MCP sidecar  
6. **MicroFreakEditor** — MIDI bridge after HW validation  
7. **fs-sampler** / **gateway-synth** — after audio I/O / packaging  
8. **fs-dmx-pro** — only after real DMX output + frontend  
9. **ambi-ir-lite** — fold into ambi-a_ir or archive  

---

## Uploaded vs Prior Roadmap Drift

| Prior roadmap name | Uploaded reality | Action |
|--------------------|------------------|--------|
| fs-cos-vis as "3D studio viz" | Cosmic Metal show + DMX app | Corrected |
| hue-dmx as Node Hue bridge | Full Swift spatial lighting MVP | Corrected |
| MicroFreak as Python/WebMIDI | SwiftUI CoreMIDI app | Corrected |
| ambi-ir-lite as ready tool | Empty docs / early skeleton | Corrected |
| — | gateway-synth | **Added** |
| — | fs-sampler | **Added** |
| — | fs-dmx-pro | **Added** |
| — | ambi-a_ir | **Added** |
| space-tune-M32, M32-AUTOTUNE, VFXCtrl, VerseLab, multicam, alice-mic-alchemy, fs-seqarp | Not in this upload batch | Keep TBD pending local copies |

---

## Related Docs

- Per-module roadmaps: `Cursor Docs/roadmaps/modules/*.md`
- Master integration roadmap: `Cursor Docs/roadmaps/fs-os-external-projects-integration.md`
- Prior analysis: `Cursor Docs/integrations/external-projects-analysis.md`
- Live meters: FS-OS Dashboard → **Modules**
