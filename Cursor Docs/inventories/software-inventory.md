# Software inventory — Flyover Studio OS

Single-row-per-item inventory for **production-critical applications** (DAWs, notation, controllers, utilities). Expand as licenses and tools are added.

| ID | Vendor | Product | Version | Role | License / machine | Notes | Status |
|----|--------|---------|---------|------|-------------------|-------|--------|
| SW-001 | Arobas Music | **Guitar Pro** | **8** | Primary **tab + score** authoring; **MIDI export** for guitar, bass, keys, and **GM drum** parts | **Key:** `.secrets/license-keys.md` (gitignored) | Canonical context: `Cursor Docs/context/guitar-pro-midi-context.md`; export workflow: `Cursor Docs/workflows/guitar-pro-8-midi-export.md`; storage policy: `Cursor Docs/inventories/license-keys-storage.md` | Active |
| SW-002 | PreSonus | **Studio One** | TBD | Primary DAW — recording, mixing, arrangement, External Instruments | **Key:** `.secrets/license-keys.md` | FaderPort 16 native support; External Instrument routing for Poly D, MicroFreak, Plinky, VFX-SD | Active |
| SW-003 | Native Instruments | **Maschine 3** | TBD | Beat-making, sampling, NI sound library host; runs standalone or as VSTi in Studio One | **Key:** `.secrets/license-keys.md` | Groups A–D for ALLORE; NI expansion packs (West Coast Gold, Lone Forest, Street Swarm, Solar Breeze) | Active |
| SW-004 | Native Instruments | **Traktor Pro** | TBD | DJ performance and library management | **Key:** `.secrets/license-keys.md` | Traktor library toolkit in `tools/traktor-library/`; S2 MK1 controller mapping | Active |
| SW-005 | Arturia | **MIDI Control Center** | Latest | Beatstep Pro configuration — channel assignments, encoder/pad MIDI maps, sequencer settings | Free (bundled) | Set Seq1→ch11, Seq2→ch12, Drum→ch13; USB vs DIN output filtering | Active |
| SW-006 | Joué | **Joué Editor** | Latest | MIDI/MPE mapping for Joué Play overlays (requires Pro Option) | Free (with Pro Option) | Per-overlay channel presets: Keys→ch4, Piano→ch5, Guitar→ch6, Drum→ch7, Audio→ch8 | Active |
| SW-007 | Behringer | **Synthtool** | Latest | Poly D global settings — MIDI channel, transpose, pitch bend range via SysEx | Free | Alternative to manual SysEx commands | Active |
| SW-008 | PreSonus | **Universal Control** | Latest | FaderPort 16 firmware updates + Quantum interface management (UC Surface) | Free | Required for FaderPort firmware; Quantum preamp MIDI control config | Active |
| SW-009 | FS-Tech | **NeuralMix Studio** | **2.8** | AI DAW, Live Multitrack DSP, 17 native JUCE 8 plugins (34 VST3/AU), 32 built-in DSP, Pro 4-Deck DJ, DMX, Dual-Bus Video Wall, Ambi-Alice 3D Acoustics, `/api/mcp` | In-house (FS-Tech) | Backend `:5001`, Vite `:5173`; canonical context `Cursor Docs/context/neuralmix-context.md`; plugins `Cursor Docs/inventories/neuralmix-plugins.md` | Active |
| SW-010 | FS-Tech | **fs-maestro MCP Server** | TBD | MCP server for studio orchestration and multi-agent control plane | In-house (FS-Tech) | Registry slot in `config/mcp-servers.example.json`; context `Cursor Docs/context/fs-maestro-context.md` | Active — config TBD |
| SW-011 | Apple | **Logic Pro** | TBD | Secondary macOS DAW; target for `tools/daw-rig-generator/` templates & AU plugins | macOS App Store | Receives NeuralMix AU bundles (`~/Library/Audio/Plug-Ins/Components`) and DAW rig packs | Active |
| SW-012 | FS-Tech | **FS-COS-VIS (FS DMX Vision)** | Beta | Hybrid macOS cosmic audio-reactive visualization, fractal/liquid lightshow & Art-Net/sACN DMX | In-house (FS-Tech) | GitHub `athompson36/fs-cos-vis`; HTTP/MIDI/OSC control plane | Active — beta |
| SW-013 | FS-Tech | **FS-Sampler (PadSmith)** | Starter | Standalone macOS mono/stereo sampler & 4x4 pad kit exporter for Maschine | In-house (FS-Tech) | GitHub `athompson36/fs-sampler`; JUCE C++20 architecture | Planned / starter |

## Related files

- Store **source** scores next to each project (e.g. under `Projects/<project>/scores/` or `Projects/<project>/tablature/`) — path convention `TBD` until standardized.
- **Exports:** `.mid` (MIDI), optional `.pdf` (print), optional `.gp` / package — treat **source** `.gp` as project truth; regenerate MIDI after edits.
- **Manuals:** `Cursor Docs/inventories/manuals-reference.md` — URLs for all hardware/software documentation.
