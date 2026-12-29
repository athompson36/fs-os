# NeuralMix Studio 2.8 — Plugin Inventory

Single-row-per-plugin inventory for **FS-Tech NeuralMix Studio 2.8** native **C++20 JUCE 8** plugins (`17` processors & instruments → `34` compiled `VST3` & `AU` bundles) plus built-in Web Audio / AudioWorklet DSP summary.

CPU Tier follows `FS-Plugin-List/Flyover_Studios_Plugin_Cleanup_Strategy.md` Phase 9 (`Green` = Live Safe, `Yellow` = Studio Only, `Red` = Heavy Sound Design / Spatial) and Phase 10 NeuralMix readiness tags.

## Native JUCE 8 Plugin Suite (`VST3` + `AU`)

| ID | Plugin | Category | Formats | CPU Tier | NeuralMix Readiness | Role / Studio Tie-In | Status |
|---|---|---|---|---|---|---|---|
| NMCS | **NeuralChannelStrip** | Console | VST3, AU | Green | Native · Automation Safe | 1:1 Midas M32 / Allen & Heath Qu-16 channel strip (Trim, Phase, HPF, Gate, 4-Band PEQ, Comp, Out) | Active |
| NMEQ | **NeuralEQPro** | Equalizer | VST3, AU | Green | Native · Automation Safe | 4-Band Parametric EQ + Variable Slope HPF; core mix template | Active |
| NMCP | **NeuralComp** | Dynamics | VST3, AU | Green | Native · Sidechain Ready | Soft-Knee VCA / Console Dynamics Compressor with Parallel Mix | Active |
| NMGT | **NeuralGate** | Dynamics | VST3, AU | Green | Native · Live Bleed Safe | Precision Noise Gate & Stage Bleed Suppressor with Sidechain HPF | Active |
| NMLM | **NeuralLimit** | Mastering | VST3, AU | Green | Native · True-Peak Safe | Transparent Brickwall True-Peak Limiter for master bus safety | Active |
| NMTB | **NeuralTube** | Saturation | VST3, AU | Green | Native · Parameter Stable | 2-Inch Tape, Triode Tube, Warm Console & Fuzz Saturator | Active |
| NMVB | **NeuralVerb** | Reverb | VST3, AU | Green | Native · Automation Safe | Algorithmic Studio Hall & Plate Reverb with Wet Low-Cut | Active |
| NMDL | **NeuralDelay** | Delay | VST3, AU | Green | Native · Tempo Synced | Stereo Ping-Pong & Analog Tape Echo | Active |
| NMOZ | **NeuralOzoneMaster** | Mastering | VST3, AU | Yellow | Native · Studio Mastering | Stabilizer EQ, Tape Exciter, M/S Imager & IRC Maximizer | Active |
| NMTN | **NeuralTunePro** | Pitch | VST3, AU | Green | Native · Vocal Safe | Vocal Pitch Center, Vibrato Drift & Formant Shaper | Active |
| NMRG | **NeuralRigAmp** | Amp / FX | VST3, AU | Yellow | Native · Cab Sim | Multi-Amp Guitar/Bass/Synth Head, Cab Sim & Stompbox Overdrive/Delay (companion to HW-016 HeadRush Core) | Active |
| NM73 | **Neural1073** | Analog | VST3, AU | Green | Native · Parameter Stable | British Class-A 1073 Marinair Transformer Preamp & Inductor EQ | Active |
| NMSL | **NeuralSSLBus** | Analog | VST3, AU | Green | Native · Mix Bus Glue | 4000 G-Series Stereo VCA Mix Bus Glue Compressor | Active |
| NM76 | **Neural76FET** | Analog | VST3, AU | Green | Native · Ultra-Fast FET | Blackface Rev-D/E Ultra-Fast FET Limiter + All-Buttons-In Nuke Mode | Active |
| NMAA | **NeuralAmbiAlice** | Spatial 3D | VST3, AU | Red | Native · 3D Ambisonics | Ambi-Alice 4-Capsule A-Format → B-Format (AmbiX ACN/SN3D or FuMa) + 3D Euler Rotator + Virtual Stereo Decoder | Active |
| NMPL | **NeuralPlinky** | Instrument | VST3, AU | Yellow | Native · 12-Voice Synth | Polyphonic 12-voice Plinky+/Plinky 12 wavetable/granular synth + 2-pole LPG & Shimmer (paired with HW-018 Plinky) | Active |
| NMDR | **NeuralDrummer** | Instrument | VST3, AU | Green | Native · GM MIDI Ch 10 | GM MIDI multi-mic studio acoustic drummer (Close/Overhead/Room balance, tuning, parallel crush; pairs with GP8 & Maschine) | Active |

## Built-In Web Audio / AudioWorklet DSP Suite (`32` Processors)

Hosted natively inside NeuralMix Studio (`plugins/dsp/pluginCatalog.js` + `WamHost.js`):
- Core 13 worklet/DSP processors: `NeuralEQ Pro`, `NeuralComp Studio`, `NeuralLimit Mastering`, `NeuralGate VAD`, `NeuralVerb Space`, `NeuralDelay Tape`, `NeuralGlow Saturator`, `NeuralChorus Ensemble`, `NeuralPhaser 6-Stage`, `NeuralFilter Auto`, `NeuralWidth Imager`, `NeuralCrush Worklet`, `NeuralSynth Poly`.
- Classic studio emulations (Optical/FET/Tube/VCA Comp, Tape/Digital/Ping-Pong/BBD/Dub Delay, Spring/Plate/Hall/Cathedral/Shimmer Reverb, Surround Spatial FX) + **NeuralDrummer Pro v3.0** (6 studio kits, 20 grooves, 12 fills) + **WAM2** dynamic host.

## Related Documentation

- `Cursor Docs/context/neuralmix-context.md` — NeuralMix Studio 2.8 endpoints, hardware bridges, and architecture
- `Cursor Docs/context/plugin-ecosystem.md` — Third-party plugin counts (191 FX, 30 Instruments, 105 NI items)
- `FS-Plugin-List/Flyover_Studios_Plugin_Cleanup_Strategy.md` — 10-phase cleanup & NeuralMix preparation strategy
