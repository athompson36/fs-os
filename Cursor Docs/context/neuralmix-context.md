# NeuralMix Studio 2.8 — Studio Context

**Role in Flyover Studios:** All-in-one AI-powered DAW, Live Multitrack DSP Suite, Pro 4-Deck DJ Studio, Live Venue FOH Cockpit, Independent Dual-Bus Stage Video Wall / Livestream & 1960s Liquid Lightshow Studio, Venue 2D/3D CAD, 3D Ambisonic Room Measurement (`Ambi-Alice`), and Universal Plugin Host developed by **FS-Tech**.

---

## Architecture & Local Endpoints

| Service | Default Port / Path | Purpose |
| :--- | :--- | :--- |
| **Backend (Flask)** | `http://127.0.0.1:5001` | Core REST API, plugin host bridge, hardware bridges, DMX, acoustics, MCP |
| **Frontend (Vite)** | `http://127.0.0.1:5173` | 24-page frosted-glass studio workspace + `Cmd/Ctrl+K` Studio AI Agent |
| **Native Desktop App** | `dist/mac/NeuralMix Studio.app` | Packaged macOS bundle |
| **Floating Plugin UI Host** | `NeuralMixPluginHost.app` | Persistent native macOS floating VST3/AU UI window host |
| **MCP Endpoint** | `http://127.0.0.1:5001/api/mcp` | Methods: `ping`, `get_plugin_list`, `get_session_metadata`, `ai_inference`, `osc_route` |

---

## Key Backend REST Blueprints (`:5001`)

- `/api/projects/*` — Organized project hierarchy (`projects/<slug>/<module>/*.json`)
- `/api/plugins/*` — VST3/AU/CLAP scanner, native plugin lifecycle & JUCE floating UI host
- `/api/hardware/faderport/*` — Native macOS CoreMIDI bridge for PreSonus FaderPort 16/8 OLED & Behringer X-Touch
- `/api/ni-hardware/*` — Direct `libusb-1.0` HID bridge for Kontrol S5/S2/F1 & Maschine Studio
- `/api/dmx/*` & `/api/venue/*` — DMX512/Art-Net/sACN, Empire Black Box 8-fixture venue, Vibrio `.vibriodata`, 44-profile Audio+DMX CAD
- `/api/room-tuning/*` & `/api/console/*` — Auto-EQ, Ambi-Alice 3D reflections, Midas M32 OSC & Allen & Heath Qu-16 MIDI recall
- `/api/broadcast/*` — Independent Dual-Bus Stage Video Wall (Bus A) & Livestream (Bus B) + 60s Liquid Lightshow
- `/api/llm/*` & `/api/mcp` — Multi-provider Studio AI Agent & FS-Tech MCP tool server

---

## Plugin Hosting Tiers (4-Tier Architecture)

1. **17 Native JUCE 8 Studio Plugins (`34` compiled `VST3` + `AU` bundles)** — Canonical single-row inventory in `Cursor Docs/inventories/neuralmix-plugins.md`.
2. **32 Built-In Web Audio & `AudioWorklet` DSP Plugins** — Zero-install in-browser processors (`NeuralEQ Pro`, `NeuralComp Studio`, `NeuralLimit Mastering`, `NeuralGate VAD`, `NeuralVerb Space`, `NeuralDelay Tape`, `NeuralGlow Saturator`, `NeuralChorus Ensemble`, `NeuralPhaser 6-Stage`, `NeuralFilter Auto`, `NeuralWidth Imager`, `NeuralCrush Worklet`, `NeuralSynth Poly`, plus studio emulations & NeuralDrummer Pro v3.0).
3. **WAM2 (Web Audio Modules 2.0)** — Dynamic URI module host.
4. **External OS VST3 / AU / CLAP Plugins** — Hosted via backend bridge alongside the studio's 326 third-party plugins (`Cursor Docs/context/plugin-ecosystem.md`).

---

## Direct Ties to Flyover Studio OS Hardware & Workflows

| NeuralMix Feature / Plugin | Flyover Studio OS Counterpart |
| :--- | :--- |
| **`NeuralPlinky (NMPL)`** | **`HW-018` Plinky** (USB Ch 3) + `Plinky/` preset packs & 11 wavetable folders |
| **`NeuralDrummer (NMDR)`** | **GM Drums (Ch 10)**, **Guitar Pro 8 (`SW-001`)** MIDI export, Maschine 16-step scratch pads |
| **`NeuralChannelStrip (NMCS)`** | Midas M32 / Allen & Heath Qu-16 1:1 console recall |
| **`NeuralRigAmp (NMRG)`** | Software companion / backup to **`HW-016` HeadRush Core** (DIN Ch 15) |
| **`NeuralAmbiAlice (NMAA)`** | 4-capsule A-Format → B-Format spatial processing (`ambi-a_ir` / `AmbiIRverb`) |
| **FaderPort 16 & NI HID Bridges** | **`HW-010` FaderPort 16** & **`HW-009` Maschine Studio** |
| **Pro 4-Deck DJ Studio (`collection.nml`)** | **`SW-004` Traktor Pro** & `tools/traktor-library/` |
| **`.dawproject` Interchange** | **`SW-002` Studio One** & **`tools/daw-rig-generator/`** |
| **Phase 10 Cleanup Readiness** | `FS-Plugin-List/Flyover_Studios_Plugin_Cleanup_Strategy.md` (automation safety, CPU predictability, parameter stability) |
