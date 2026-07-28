# External Projects Integration Roadmap

## Overview

Integration of external studio modules into Flyover Studio OS. Updated **2026-07-28** after source audit of 11 uploaded repositories.

**Live tracking:** Dashboard → **Modules** (color-coded meters → per-module roadmaps)  
**Status data:** `Cursor Docs/inventories/module-status.json`  
**Full audit:** `Cursor Docs/audits/external-projects/full-audit-2026-07-28.md`

## Project Date
Created: July 28, 2026 · Last audit: July 28, 2026

---

## Scoreboard (post-audit)

| Module | Code | Docs | Integration | Maturity | Priority |
|--------|------|------|-------------|----------|----------|
| fs-cos-vis | 80% | 92% | **86%** | late-beta | P0 |
| Music Intelligence | 85% | 88% | **90%** | beta | P0 (in-repo) |
| Artist Context | 80% | 85% | 75% | beta | P0 (in-repo) |
| m5-midi-chords | 88% | 90% | 62% | late-beta | P1 |
| hue-dmx | 82% | 78% | 62% | beta | P1 |
| ambi-a_ir | 82% | 78% | 60% | late-beta | P1 |
| neural-mix | 58% | 70% | 55% | beta | P2 |
| AmbiIRverb | 72% | 55% | 50% | early | P2 |
| MicroFreakEditor | 52% | 70% | 42% | early | P2 |
| Voice & Audio | 70% | 90% | 40% | early | P1 (UI) |
| fs-sampler | 58% | 45% | 35% | early | P3 |
| gateway-synth | 68% | 55% | 28% | beta | P3 |
| fs-dmx-pro | 22% | 48% | 28% | early | P4 |
| ambi-ir-lite | 38% | 15% | 25% | early | P4 (fold/archive) |

**External average:** Code 64% · Docs 63% · Integration 48%

---

## Project Categories (corrected)

### Lighting & Visual
1. **hue-dmx** — Swift spatial Hue + Art-Net/sACN MVP (not a Node stub)
2. **fs-cos-vis** — Metal cosmic show + DMX (late beta; highest readiness)
3. **fs-dmx-pro** — Flask/Docker RockPro64 backend (early; not tour-ready)

### MIDI & Hardware
4. **m5-midi-chords** — M5Stack CoreS3 firmware (late beta)

### Synthesizer / Sound Design
5. **MicroFreakEditor** — SwiftUI CoreMIDI editor (early)
6. **gateway-synth** — Python psychoacoustic synth + Qt app (**added**)
7. **fs-sampler** — JUCE PadSmith sampler (**added**)

### AI Audio
8. **neural-mix** — Flask + React VerseLab/NeuralMix (beta; REST/MCP)

### Spatial Audio
9. **ambi-a_ir** — Primary ambisonic IR capture (**added**; prefer over lite)
10. **AmbiIRverb** — JUCE VST3/AU hybrid reverb (code ahead of docs)
11. **ambi-ir-lite** — Early skeleton; fold into ambi-a_ir or archive

### FS-OS Core (in-repo)
12. **Music Intelligence** · **Artist Context** · **Voice & Audio**

### Pending upload (TBD)
- space-tune-M32, M32-AUTOTUNE-FOH, VFXCtrl, VerseLab, multicam, alice-mic-alchemy, fs-seqarp

---

## Master TODO List

### P0 — This sprint
- [x] Full source audit of 11 uploaded repos
- [x] Module status JSON + per-module roadmaps
- [x] Dashboard Modules page with color meters → roadmaps
- [ ] Refresh stale docs for AmbiIRverb, fs-dmx-pro, gateway-synth, fs-sampler
- [ ] Voice & Audio dashboard UI panels
- [ ] FS-OS bridge skeleton for fs-cos-vis (OSC/HTTP)

### P1 — Near term
- [ ] MIDI wrap for m5-midi-chords under `tools/midi-devices/`
- [ ] hue-dmx LAN RPC → dashboard lighting panel
- [ ] ambi-a_ir IR library catalog in Music Intelligence
- [ ] Align MicroFreakEditor FS-OS plan to Swift (not Python/WebMIDI)
- [ ] Artist Context + Voice Audio UI on dashboard

### P2 — Medium
- [ ] neural-mix REST/MCP sidecar registration
- [ ] AmbiIRverb build + plugin inventory entry
- [ ] MicroFreak HW MIDI validation + Seq clock

### P3 — Later
- [ ] fs-sampler real audio I/O + melodic chop
- [ ] gateway-synth packaging + FS-OS launch hook
- [ ] VST3 path for gateway-synth (optional)

### P4 — Hold
- [ ] fs-dmx-pro: real DMX write path + frontend before investing
- [ ] ambi-ir-lite: merge into ambi-a_ir or archive
- [ ] Pending-upload modules when local copies arrive

### Doc hygiene (from audit)
- [ ] fs-dmx-pro: root README + honest progress rewrite + .cursor context
- [ ] ambi-ir-lite: fill or remove empty `docs/` stubs
- [ ] AmbiIRverb: rewrite `docs/CURRENT_STATE.md`
- [ ] hue-dmx: remove "starter" framing from README/.cursor
- [ ] gateway-synth: refresh `docs/CONTEXT.md`
- [ ] fs-sampler: rewrite README claiming scaffold
- [ ] neural-mix: temper FINAL_STATUS; add .cursor context
- [ ] ambi-a_ir: document dual-tree (root vs ios/) clearly
- [ ] fs-cos-vis: expand .cursor context for Show Director

---

## Integration Phases (revised)

### Phase A — Control plane (now)
1. Dashboard Modules tracking (**done**)
2. fs-cos-vis OSC/HTTP bridge
3. Voice Audio + Artist Context UI
4. Doc hygiene P0/P1

### Phase B — Lighting + MIDI
1. hue-dmx scene control from FS-OS
2. m5-midi-chords MIDI bridge + status
3. Shared tempo sync with Music Intelligence

### Phase C — Spatial + AI
1. ambi-a_ir → IR library → AmbiIRverb
2. neural-mix stem jobs via MCP/REST

### Phase D — Editors + samplers
1. MicroFreakEditor MIDI bridge
2. fs-sampler / gateway-synth launch + catalog

### Phase E — Heavy hardware
1. fs-dmx-pro only after real output
2. Pending M32 / multicam / VFXCtrl when uploaded

---

## Per-module roadmaps

| Module | Roadmap |
|--------|---------|
| hue-dmx | [`modules/hue-dmx.md`](modules/hue-dmx.md) |
| fs-cos-vis | [`modules/fs-cos-vis.md`](modules/fs-cos-vis.md) |
| fs-dmx-pro | [`modules/fs-dmx-pro.md`](modules/fs-dmx-pro.md) |
| m5-midi-chords | [`modules/m5-midi-chords.md`](modules/m5-midi-chords.md) |
| MicroFreakEditor | [`modules/microfreak-editor.md`](modules/microfreak-editor.md) |
| gateway-synth | [`modules/gateway-synth.md`](modules/gateway-synth.md) |
| fs-sampler | [`modules/fs-sampler.md`](modules/fs-sampler.md) |
| neural-mix | [`modules/neural-mix.md`](modules/neural-mix.md) |
| ambi-ir-lite | [`modules/ambi-ir-lite.md`](modules/ambi-ir-lite.md) |
| AmbiIRverb | [`modules/ambiirverb.md`](modules/ambiirverb.md) |
| ambi-a_ir | [`modules/ambi-a-ir.md`](modules/ambi-a-ir.md) |
| Music Intelligence | [`modules/music-intelligence.md`](modules/music-intelligence.md) |
| Artist Context | [`modules/artist-context.md`](modules/artist-context.md) |
| Voice & Audio | [`modules/voice-audio.md`](modules/voice-audio.md) |

---

## Success criteria

- All modules visible on Dashboard Modules with live % from `module-status.json`
- Click meter → opens that module's roadmap in document viewer
- Integration ≥ 70% for P0/P1 modules before claiming "integrated"
- Docs status = `current` for any module marked maturity ≥ beta in FS-OS

---

## Related

- [`Cursor Docs/audits/external-projects/full-audit-2026-07-28.md`](../audits/external-projects/full-audit-2026-07-28.md)
- [`Cursor Docs/integrations/external-projects-analysis.md`](../integrations/external-projects-analysis.md)
- [`Cursor Docs/inventories/module-status.json`](../inventories/module-status.json)
