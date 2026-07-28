# External Projects — Repository Analysis

## Analysis Date
July 28, 2026

## Overview

This document provides a comprehensive analysis of 11 external project repositories uploaded for integration into Flyover Studio OS. Each project has been extracted, analyzed for architecture, technology stack, and integration requirements.

---

## Project Inventory

| # | Project Name | Size | Technology | Status | Complexity |
|---|--------------|------|------------|--------|------------|
| 1 | **hue-dmx** | 218KB | Swift/SwiftUI (macOS) | Beta | High |
| 2 | **fs-cos-vis** | 5.0MB | Swift/Metal (macOS) | Late Beta | Very High |
| 3 | **m5-midi-chords** | 1.6MB | C++/ESP32 (M5Stack) | Production | High |
| 4 | **neural-mix** | 7.7MB | Python/React/Electron | Production | Very High |
| 5 | **MicroFreakEditor** | 59KB | Swift/SwiftUI (macOS/iPadOS) | Early | Medium |
| 6 | **gateway-synth** | 58KB | Python/PySide6 | Beta | Medium |
| 7 | **fs-sampler** | 116KB | C++/JUCE (macOS) | Early | High |
| 8 | **ambi-ir-lite** | 5.0MB | Python | Early | Medium |
| 9 | **AmbiIRverb** | 60KB | C++/JUCE (VST/AU) | Early | High |
| 10 | **ambi-a_ir** | 5.4MB | Mixed | Early | High |
| 11 | **fs-dmx-pro** | 170KB | Python/Flask/Docker | Beta | Very High |

---

## Detailed Analysis

### 1. hue-dmx (FS Hue Spatial Lighting)

**Repository**: `hue-dmx-main`

#### Purpose
Music-reactive spatial lighting system for Philips Hue and DMX fixtures. Combines audio analysis with 2D floor plan rendering and effect generation.

#### Technology Stack
- **Language**: Swift
- **UI**: SwiftUI (macOS)
- **Platform**: macOS 14+
- **Build**: XcodeGen (`project.yml`)
- **Package**: Swift Package Manager
- **Audio**: AVFoundation, Core Audio, Accelerate (FFT)
- **Lighting Protocols**: Hue Entertainment API, Art-Net, sACN

#### Architecture
```
App/LightingControlApp/          macOS SwiftUI app
Package/Sources/LightingCore/    Core engine (audio, fixtures, effects)
Package/Tests/LightingCoreTests/ Unit tests
Docs/                            Product/architecture docs
Docs/superpowers/                Design specs & implementation plans
Samples/                         Fixture profiles, floor plans, presets
Scripts/                         Verification scripts
```

#### Key Features
- Hue Bridge discovery and pairing
- Audio capture (mic/system audio)
- FFT bands, transients, tempo/beat detection
- 2D floor plan with fixture placement
- Spatial effect rendering
- Hue Entertainment streaming
- Art-Net and sACN output
- Blackout, grand master, fixture identify
- Scene presets (import/export)

#### Integration Points
1. **Audio Input**: Integrate with FS-OS Audio Capture system
2. **MIDI Sync**: Sync tempo with Music Intelligence BPM detection
3. **Performance Control**: Voice commands to trigger scenes
4. **Dashboard**: Real-time fixture status, scene browser
5. **Automation**: Artist Context preferences for lighting moods

#### Integration Complexity: **High**
- **Reason**: macOS-only SwiftUI app, requires Hue Bridge, DMX hardware adapters
- **Strategy**: Run as separate macOS app, controlled via inter-process communication (REST API + WebSocket)

---

### 2. fs-cos-vis (FS DMX Vision)

**Repository**: `fs-cos-vis-main`

#### Purpose
Hybrid macOS performance application: real-time cosmic audio-reactive visualization, fractal/liquid-light scene authoring, lighting patch/cue/stage workflows, DMX output (Art-Net/sACN).

#### Technology Stack
- **Language**: Swift
- **UI**: SwiftUI (macOS)
- **Rendering**: Metal shaders
- **Platform**: macOS 14+
- **Build**: XcodeGen (`project.yml`)
- **Audio**: AVFoundation, Accelerate (FFT, beat detection)
- **Lighting**: Art-Net, sACN over UDP
- **Control**: OSC, MIDI, HTTP, WebSocket

#### Architecture
```
App/FSDMXVision/                 macOS SwiftUI app
VisualizationEngine/             Metal shaders, audio, rendering
LightingEngine/                  DMX patch, cues, stage, modulation
Docs/                            Product audit, feature status, roadmap
Scripts/                         Operator scripts, CI/CD
.github/workflows/               CI (unit tests, show package smoke)
```

#### Key Features
**Live Show**:
- Performance preview
- Cue strips
- Tempo sync
- Recording
- Haze safety
- Palette access

**Scene Studio**:
- Fractal/liquid/overlay authoring
- Palette editor (consolidated)

**Controller**:
- Tempo control
- MIDI learn
- Faders
- DMX group controls

**Lighting Workspace**:
- Patch editor
- Cue management
- Stage layout
- Modulation
- Fixture verification
- JSON tools

**Settings**:
- Remote control (OSC, HTTP, WebSocket)
- Audio input selection
- DMX transports (Art-Net, sACN)
- AI settings
- Auto-updates (Sparkle)
- Show package import/export

#### Integration Points
1. **Audio Integration**: Share audio input with FS-OS
2. **BPM Sync**: Sync with Music Intelligence tempo detection
3. **Performance Control**: Voice commands for scene/cue triggering
4. **Dashboard**: Scene browser, cue list, DMX patch viewer
5. **Session Recording**: Archive performances alongside music sessions

#### Integration Complexity: **Very High**
- **Reason**: Large codebase, Metal rendering, late-stage beta, DMX hardware, macOS-only
- **Strategy**: Run as standalone macOS app, expose REST/WebSocket/OSC API for FS-OS control

---

### 3. m5-midi-chords (M5Stack CoreS3 MIDI Chords)

**Repository**: `m5-midi-chords-main`

#### Purpose
Touchscreen MIDI instrument firmware for M5Stack CoreS3 (ESP32-S3): chord performance, 16-step sequencer, X-Y CC control, transport/clock, USB/BLE/DIN MIDI.

#### Technology Stack
- **Language**: C++ (Arduino/ESP32)
- **Platform**: ESP32-S3 (M5Stack CoreS3)
- **Build**: PlatformIO
- **MIDI**: USB MIDI, BLE MIDI, optional DIN UART
- **Display**: M5Stack touchscreen (320x240)
- **Storage**: NVS (flash), optional microSD

#### Architecture
```
src/main.cpp                     CoreS3 app entry, shared state
src/screens/*.cpp                Per-screen logic (Play, Sequencer, XY, Settings)
src/ChordModel.{h,cpp}           Key-aware chord generation
src/AppSettings.{h,cpp}          Settings data
src/SettingsStore.{h,cpp}        NVS persistence
src/SdBackup.{h,cpp}             Optional microSD backup
src/MidiOut.{h,cpp}              MIDI fan-out to USB/BLE/DIN
test/                            Native unit tests
docs/                            UX spec, persistence, MIDI stack
```

#### Key Features
- **Play Surface**: 8 chord pads (I, ii, iii, IV, V, vi, ♭VII), center tonic, key/mode editor
- **Sequencer**: 16-step grid (4 bars × 4 beats), 3 lanes, quantize/swing/probability, chord picker
- **X-Y Control**: 2-axis CC pad, configurable CC assignments
- **Transport**: Clock, play/stop/rec, metronome, count-in, BPM
- **MIDI**: USB + BLE MIDI output, optional DIN MIDI in/out
- **Persistence**: NVS storage, microSD backup/restore
- **Settings**: MIDI channels, transpose, brightness, auto-dim, arpeggiator

#### Integration Points
1. **MIDI Routing**: Route M5Stack MIDI output to FS-OS MIDI channels
2. **Chord Suggestions**: Integrate with Artist Context for harmonic preferences
3. **Sequencer Sync**: Sync transport/clock with DAW/Traktor
4. **Dashboard**: M5Stack status monitor, chord palette browser
5. **Backup**: Auto-backup M5Stack patterns to FS-OS project folders

#### Integration Complexity: **High**
- **Reason**: Embedded hardware (ESP32), requires M5Stack CoreS3, USB/BLE MIDI routing
- **Strategy**: MIDI bridge (USB or BLE) to FS-OS MIDI subsystem, REST API for configuration

---

### 4. neural-mix (NeuralMix AI Audio Separation)

**Repository**: `neural-mix-main`

#### Purpose
AI-powered audio stem separation (vocals, drums, bass, other) with DAW interface, real-time playback, FX chains, AI mixing assistant, preset management.

#### Technology Stack
- **Backend**: Python/Flask
- **Frontend**: React/TypeScript + Electron
- **AI**: PyTorch (Demucs, Spleeter models)
- **Audio**: sounddevice, librosa, pydub
- **LLM**: Local Ollama integration
- **MCP**: MCP server for tool integration
- **Build**: npm (frontend), pip (backend)
- **Deployment**: macOS (Electron + native), Windows (NSIS + portable)

#### Architecture
```
core/audio_engine/               Real-time playback, gain staging, routing
core/normalization/              Peak-based gain matching
core/beat_detection/             Tempo detection, grid alignment
ui/components/                   React DAW interface components
ui/styles/                       Themed Tailwind CSS
plugins/native_fx/               18 built-in audio effects
plugins/vst_wrappers/            VST/AU plugin scanner
ai/model_inference/              AI mixing service, model integration
ai/presets/                      FX chain prompts, preset management
ai/local_llm/                    Local LLM service (Ollama)
mcp_server/api/                  MCP protocol server
deploy/mac/                      macOS build pipeline
deploy/windows/                  Windows build pipeline
frontend/                        Electron app shell
backend/                         Flask API (stem separation, beat detection)
```

#### Key Features
- **Stem Separation**: AI-based separation (vocals, drums, bass, other)
- **DAW Interface**: Multi-track playback, waveform editor, timeline
- **Real-time Effects**: 18 native FX + VST/AU support
- **AI Mixing Assistant**: Local LLM for track naming, mixing suggestions
- **Beat Detection**: Smart tempo detection, grid alignment
- **Presets**: FX chain library, audio fingerprinting
- **MCP Server**: Remote control, diagnostics
- **Export**: Export stems, mix, individual tracks

#### Integration Points
1. **Stem Library**: Integrate with Music Intelligence library catalog
2. **AI Mixing**: Combine with Artist Context for personalized mixing
3. **Track Analysis**: Feed stem features to duplicate detection
4. **Dashboard**: Stem player UI panel, separation job queue
5. **Voice Control**: "Separate vocals from [song]" command

#### Integration Complexity: **Very High**
- **Reason**: Large codebase, AI models (PyTorch), Electron app, cross-platform
- **Strategy**: Run as separate Electron app, expose REST API + MCP server for FS-OS control

---

### 5. MicroFreakEditor (Arturia MicroFreak Editor)

**Repository**: `MicroFreakEditor-main`

#### Purpose
Standalone 1:1+ editor for Arturia MicroFreak synthesizer with Pigments-inspired UI. Real-time MIDI editing (CC + NRPN).

#### Technology Stack
- **Language**: Swift
- **UI**: SwiftUI
- **Platform**: macOS 14+, iPadOS 17+
- **MIDI**: CoreMIDI
- **Build**: Xcode (multiplatform app)

#### Architecture
```
MicroFreakEditorApp/App/         App entry, global state
MicroFreakEditorApp/Domain/      Synth model, parameters, presets, sequencer
MicroFreakEditorApp/MIDI/        CoreMIDI, mapping, throttling, logging
MicroFreakEditorApp/UI/          Views, theme, custom controls
```

#### Key Features
- **Real-time Editing**: MIDI CC + NRPN parameter control
- **Pigments-like UI**: Sections, inspector, modulation visualization
- **Seq/Arp Grid**: Device mode (write to MicroFreak), App mode (in-app sequencer)
- **Presets**: Local JSON snapshots (v1), SysEx dumps (later)
- **Optimistic State**: UI updates immediately, transmits MIDI

#### Integration Points
1. **MIDI Routing**: Route editor MIDI to FS-OS MIDI channels
2. **Preset Library**: Integrate MicroFreak presets with FS-OS plugin ecosystem
3. **Dashboard**: MicroFreak parameter monitor, preset browser
4. **Session Context**: Save MicroFreak settings per project/song
5. **Voice Control**: "Load MicroFreak preset [name]" command

#### Integration Complexity: **Medium**
- **Reason**: Swift/SwiftUI app, requires MicroFreak hardware, MIDI routing
- **Strategy**: Run as separate macOS/iPadOS app, MIDI bridge + REST API for FS-OS control

---

### 6. gateway-synth (Gateway Psychoacoustic Synth)

**Repository**: `gateway-synth-main`

#### Purpose
Psychoacoustic meditation/ambient synth generating stereo WAV tracks. Binaural beats, multi-carrier tones, modulation matrix, noise layers. Standalone desktop app with real-time playback.

#### Technology Stack
- **Language**: Python
- **UI**: PySide6 (Qt)
- **Audio**: sounddevice (playback)
- **Rendering**: numpy (DSP), custom oscillators/noise
- **Platform**: macOS, Linux, Windows
- **Build**: pip (requirements.txt)

#### Architecture
```
src/render.py                    CLI: load config/patch → engine → WAV
src/engine.py                    Main render loop (layers + modulation)
src/model.py                     Patch, Layer, LFO, MatrixRow; JSON load/save
src/osc.py                       Waveforms (sine, tri, square, saw), wavetable
src/noise.py                     White, pink, brown, violet, grey noise
src/modulation.py                LFO + macro sources, matrix apply
src/dsp.py                       Limiter, normalize, fades
app/main.py                      Desktop app entry
app/ui/                          Main window, layer/modulation/master editors, transport
app/audio/stream.py              Real-time playback (sounddevice)
config/                          Patch JSON examples, legacy defaults
```

#### Key Features
- **Binaural Beats**: L/R frequency offset for brainwave entrainment
- **Multi-Carrier Tones**: Multiple octaves, customizable base frequencies
- **Modulation Matrix**: LFOs + macro envelopes → level, offset, etc.
- **Noise Layers**: White, pink, brown, violet, grey with filters
- **Wavetable Oscillators**: Morphable wavetable synthesis
- **Real-time Playback**: Standalone app with transport controls
- **Export**: WAV rendering (customizable duration, sample rate)
- **Virtual Keyboard**: Assignable to Tone or Noise layers

#### Integration Points
1. **Session Integration**: Generate Gateway tracks for meditation/focus sessions
2. **Audio Library**: Catalog rendered WAV files in Music Intelligence
3. **Dashboard**: Gateway synth control panel, patch browser
4. **Voice Control**: "Generate 10-minute meditation track" command
5. **Artist Context**: Save preferred binaural frequencies, modulation presets

#### Integration Complexity: **Medium**
- **Reason**: Python app, standalone GUI, audio rendering
- **Strategy**: Run as Python subprocess, REST API for FS-OS control, auto-catalog rendered WAVs

---

### 7. fs-sampler (PadSmith/FS-Sampler)

**Repository**: `fs-sampler-main`

#### Purpose
macOS sampling app for mono/stereo recording, drag-drop import, drum one-shot extraction, melodic chopping, 4x4 pad assignment, Maschine-compatible kit export.

#### Technology Stack
- **Language**: C++20
- **Framework**: JUCE (audio engine, UI, file support)
- **DSP**: Accelerate/vDSP (macOS)
- **Platform**: macOS
- **Build**: CMake
- **Metadata**: JSON sidecars

#### Architecture
```
src/                             Source tree scaffold
tests/                           Unit/integration tests
docs/PRD.md                      Product requirements
docs/ARCHITECTURE.md             Architecture design
.cursor/rules/                   Implementation rules
scripts/                         Helper scripts
```

#### Key Features (Planned/In Progress)
- **Record**: Mono/stereo from audio interface
- **Import**: Drag-drop WAV/AIFF
- **Waveform Editor**: Manual trim, fades, start/end editing
- **Hit Detection**: Auto-detect transients
- **Drum Extraction**: One-shot extraction mode
- **Melodic Chop**: Loop slicing, BPM detection
- **16-Pad Layout**: 4x4 kit assignment
- **Export**: Maschine-compatible kit folders
- **Non-destructive**: Preserve original recordings

#### Integration Points
1. **Audio Capture**: Integrate with FS-OS audio input system
2. **Sample Library**: Catalog extracted samples in Music Intelligence
3. **Pad Mapping**: Sync pad assignments with MIDI channels
4. **Dashboard**: Sampler UI panel, pad grid viewer
5. **Session Recording**: Auto-sample external hardware for projects

#### Integration Complexity: **High**
- **Reason**: C++/JUCE app, early stage, audio recording, macOS-only
- **Strategy**: Run as separate JUCE app, REST API + MIDI for FS-OS control

---

### 8. ambi-ir-lite (Ambisonic IR Lite)

**Repository**: `ambi-ir-lite-main`

#### Purpose
Lightweight tool for measuring and analyzing ambisonic impulse responses (IRs) for spatial audio applications.

#### Technology Stack
- **Language**: Python
- **DSP**: numpy, scipy
- **Audio**: soundfile, librosa
- **Platform**: Cross-platform
- **Build**: pip (requirements.txt), setup.py

#### Architecture
```
ambi_ir_lite/                    Python package (IR capture, processing)
examples/basic_usage.py          Usage examples
tests/                           Unit tests
docs/                            Project overview, DSP, measurement modes
setup.py                         Package setup
```

#### Key Features (Planned)
- **IR Capture**: Measure ambisonic impulse responses
- **Processing**: Analyze spatial characteristics
- **Visualization**: Frequency response, decay curves
- **Export**: Export processed IRs for use in convolution reverbs

#### Integration Points
1. **IR Library**: Catalog captured IRs in FS-OS
2. **Spatial Audio**: Provide IRs to AmbiIRverb plugin
3. **Dashboard**: IR browser, measurement interface
4. **Voice Control**: "Capture room IR" command
5. **Session Context**: Save IRs per project/room

#### Integration Complexity: **Medium**
- **Reason**: Python library, early stage, audio measurement
- **Strategy**: Import as Python module, provide REST API for FS-OS control

---

### 9. AmbiIRverb (Ambisonic IR Reverb Plugin)

**Repository**: `AmbiIRverb-main`

#### Purpose
VST/AU plugin for ambisonic convolution reverb. Multiple reverb engines (Hall, Plate, Spring, Room, Hybrid), output EQ, M/S width control, modulation tail.

#### Technology Stack
- **Language**: C++ (C++17)
- **Framework**: JUCE
- **Platform**: macOS, Windows (VST3, AU)
- **Build**: CMake, JUCE build system

#### Architecture
```
Source/PluginProcessor.cpp       Main plugin processor
Source/PluginEditor.cpp          UI editor
Source/HallEngine.cpp            Hall reverb algorithm
Source/PlateEngine.cpp           Plate reverb algorithm
Source/SpringEngine.cpp          Spring reverb algorithm
Source/RoomEngine.cpp            Room reverb algorithm
Source/HybridVerb.cpp            Hybrid reverb (multiple engines)
Source/ConvoEngine.cpp           Convolution engine
Source/OutputEQ.cpp              Post-processing EQ
Source/MsWidth.cpp               M/S stereo width control
Source/ModTail.cpp               Modulated tail
Source/Diffuser.cpp              Diffusion algorithm
docs/README.md                   Plugin documentation
tests/                           Unit tests
```

#### Key Features (Planned)
- **Multiple Engines**: Hall, Plate, Spring, Room, Hybrid, Convolution
- **Convolution**: Load custom IRs (from ambi-ir-lite or ambi-a_ir)
- **Output EQ**: Multi-band EQ post-processing
- **M/S Width**: Stereo width control
- **Modulation**: Tail modulation for movement
- **Diffusion**: Adjustable diffusion amount
- **VST3/AU**: Standard plugin formats

#### Integration Points
1. **Plugin Library**: Integrate with FS-OS plugin inventory
2. **IR Library**: Link to captured IRs from ambi-ir-lite/ambi-a_ir
3. **Dashboard**: Reverb preset browser, IR selector
4. **Session Routing**: Auto-route plugin in DAW projects
5. **Artist Context**: Save preferred reverb settings

#### Integration Complexity: **High**
- **Reason**: C++/JUCE plugin, audio processing, VST/AU build, early stage
- **Strategy**: Build as VST3/AU, scan and catalog in FS-OS plugin inventory

---

### 10. ambi-a_ir (Ambisonic A-Format IR)

**Repository**: `ambi-a_ir-main`

#### Purpose
Advanced ambisonic A-format impulse response capture and processing. Appears to be a more comprehensive version of ambi-ir-lite with additional features and scripting.

#### Technology Stack
- **Language**: Mixed (Python for scripts, likely C++ for core)
- **Platform**: macOS (primary target)
- **Build**: Xcode, Python scripts
- **Documentation**: Markdown → PDF conversion

#### Architecture
```
Scripts/configure_watch_remote_xcode.py  Xcode remote development
Scripts/md_to_pdf.py                     Documentation generation
README.md                                 Project overview
(Large repository, likely contains audio processing, UI, etc.)
```

#### Key Features (Inferred from size/structure)
- **Advanced IR Capture**: A-format ambisonic recording
- **Processing Pipeline**: Sophisticated IR processing
- **Visualization**: Likely spatial response visualization
- **Export**: Multiple IR formats
- **Xcode Integration**: macOS native app or plugin

#### Integration Points
1. **IR Library**: Catalog A-format IRs in FS-OS
2. **Spatial Audio**: Provide IRs to AmbiIRverb and other spatial tools
3. **Dashboard**: Advanced IR browser, 3D visualization
4. **Session Context**: Save A-format IRs per project/venue
5. **Voice Control**: "Capture A-format room response" command

#### Integration Complexity: **High**
- **Reason**: Large codebase, advanced DSP, macOS-specific, early stage
- **Strategy**: Run as macOS app, REST API for FS-OS control, shared IR library

---

### 11. fs-dmx-pro (FS-DMX-Pro)

**Repository**: `fs-dmx-pro-main`

#### Purpose
AI-enhanced hybrid lighting control system for tour-ready lighting rigs. Backend runs on RockPro64, frontend is native iPadOS app. DMX output via Enttec Open DMX USB, Art-Net, sACN. Features offline programming, real-time audio responsiveness, AR layout tools, AI-assisted scene creation.

#### Technology Stack
- **Backend**: Python/Flask
- **Database**: PostgreSQL
- **Cache**: Redis
- **Monitoring**: Prometheus, Grafana, AlertManager
- **Deployment**: Docker (ARM64 support)
- **Hardware**: RockPro64, Enttec Open DMX USB
- **Frontend** (planned): SwiftUI/iPadOS, ARKit, CoreML
- **Communication**: REST API, WebSocket, mDNS/Bonjour
- **AI** (planned): PyTorch for scene generation
- **Audio** (planned): Real-time audio analysis

#### Architecture
```
server/                          Flask backend (DMX, sequences, fixtures)
ai/                              AI services (PyTorch, scene generation)
audio/                           Audio processing (real-time analysis)
frontend/                        iPadOS app (planned)
mcp/                             MCP server for tool integration
docker/                          Docker containers (ARM64)
scripts/                         Automation, deployment
.github/workflows/               CI/CD
docs/ (multiple)                 Comprehensive roadmap, phase docs, monitoring
```

#### Key Features
**Backend (In Progress)**:
- **DMX Control**: Universe management, channel control, fixture control
- **Sequence Management**: CRUD, playback, timeline, import/export
- **Fixture Library**: Profiles, address management, validation
- **Real-time Communication**: WebSocket, event streaming
- **Authentication**: JWT-based, role-based access control
- **API**: REST endpoints for all operations

**Frontend (Planned)**:
- **Fixture Layout**: AR-based fixture placement
- **Offline Programming**: Local session management
- **Scene Editor**: AI-assisted scene creation
- **Live Controls**: Performance interface, cue triggering
- **Audio Reactive**: Real-time beat/FFT → lighting
- **Voice/Text Control**: Natural language commands

**AI Services (Planned)**:
- **Scene Generation**: ML-based lighting scene creation
- **Audio Analysis**: Beat detection, FFT, tempo
- **Effect Suggestion**: AI-assisted effect recommendations

#### Integration Points
1. **Lighting Control**: Unified lighting system with hue-dmx and fs-cos-vis
2. **Audio Integration**: Share audio analysis with FS-OS
3. **BPM Sync**: Sync with Music Intelligence tempo
4. **Dashboard**: DMX patch viewer, sequence browser, fixture status
5. **Performance Control**: Voice commands for scene/cue triggering
6. **Session Recording**: Archive lighting performances
7. **AR Integration**: Use iPhone/iPad for fixture layout

#### Integration Complexity: **Very High**
- **Reason**: Large distributed system, Docker, ARM64 backend, iPadOS frontend, DMX hardware, AI services, WebSocket, early stage
- **Strategy**: Run Flask backend as Docker container, expose REST API + WebSocket for FS-OS control, integrate audio analysis

---

## Technology Stack Summary

### Platform Distribution

| Platform | Projects | Notes |
|----------|----------|-------|
| **macOS** | 7 | hue-dmx, fs-cos-vis, MicroFreakEditor, fs-sampler, ambi-a_ir (native Swift/JUCE apps) |
| **Cross-platform** | 4 | neural-mix (Electron), gateway-synth (Python), ambi-ir-lite (Python), fs-dmx-pro (Docker) |
| **Embedded** | 1 | m5-midi-chords (ESP32) |
| **Plugin** | 1 | AmbiIRverb (VST/AU) |

### Language Distribution

| Language | Projects | Notes |
|----------|----------|-------|
| **Swift** | 4 | hue-dmx, fs-cos-vis, MicroFreakEditor, ambi-a_ir |
| **Python** | 5 | neural-mix, gateway-synth, ambi-ir-lite, fs-dmx-pro (backend + AI) |
| **C++** | 4 | m5-midi-chords, fs-sampler, AmbiIRverb, (ambi-a_ir core) |
| **JavaScript/TypeScript** | 1 | neural-mix (Electron frontend) |

### Framework Distribution

| Framework | Projects | Notes |
|-----------|----------|-------|
| **SwiftUI** | 4 | hue-dmx, fs-cos-vis, MicroFreakEditor, (ambi-a_ir) |
| **JUCE** | 2 | fs-sampler, AmbiIRverb |
| **Flask** | 2 | neural-mix (backend), fs-dmx-pro (backend) |
| **React/Electron** | 1 | neural-mix |
| **PySide6/Qt** | 1 | gateway-synth |
| **Arduino/ESP32** | 1 | m5-midi-chords |

---

## Integration Challenges

### 1. Platform Heterogeneity
- **Challenge**: Mix of macOS-only apps, cross-platform Python, embedded hardware
- **Solution**: Multi-tier integration strategy:
  - **Tier 1** (Native Integration): Python tools → import as modules
  - **Tier 2** (Process Integration): macOS apps → REST API + IPC
  - **Tier 3** (Bridge Integration): Embedded hardware → MIDI/OSC bridge
  - **Tier 4** (Plugin Integration): VST/AU → standard plugin hosting

### 2. Audio/MIDI Routing
- **Challenge**: Multiple audio/MIDI sources and sinks
- **Solution**: Central audio/MIDI router in FS-OS:
  - Virtual MIDI ports for inter-app routing
  - Audio loopback for audio sharing
  - WebSocket for real-time status updates

### 3. Hardware Dependencies
- **Challenge**: Many projects require specific hardware
  - hue-dmx → Hue Bridge, DMX adapters
  - fs-cos-vis → DMX adapters
  - m5-midi-chords → M5Stack CoreS3
  - fs-dmx-pro → RockPro64, Enttec Open DMX USB
- **Solution**: 
  - Optional hardware detection
  - Graceful fallback (UI disabled when hardware absent)
  - Simulation mode for development/testing

### 4. State Synchronization
- **Challenge**: Keep FS-OS dashboard in sync with external apps
- **Solution**: WebSocket-based pub/sub system:
  - Each app publishes state changes
  - FS-OS dashboard subscribes to relevant topics
  - Bidirectional control (dashboard → app commands)

### 5. Licensing and Distribution
- **Challenge**: Some projects are proprietary (hue-dmx, fs-cos-vis, fs-dmx-pro)
- **Solution**: 
  - Bundle as separate apps (not open source)
  - FS-OS acts as launcher/controller
  - Commercial licensing for distribution

---

## Recommended Integration Architecture

### Hub-and-Spoke Model

```
┌─────────────────────────────────────────────────────────────────┐
│                     Flyover Studio OS (Hub)                     │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  Dashboard   │  │ Audio Router │  │ MIDI Router  │         │
│  │   (Flask)    │  │  (Virtual)   │  │  (Virtual)   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │        Integration Layer (REST API + WebSocket)          │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                         │
    ┌────────────────────┼────────────────────┐
    │                    │                    │
    ▼                    ▼                    ▼
┌─────────┐        ┌─────────┐        ┌─────────┐
│  macOS  │        │ Python  │        │ Hardware│
│  Apps   │        │ Tools   │        │ Bridges │
└─────────┘        └─────────┘        └─────────┘
│                  │                  │
├─hue-dmx          ├─neural-mix       ├─m5-midi-chords
├─fs-cos-vis       ├─gateway-synth    │  (MIDI bridge)
├─MicroFreakEditor ├─ambi-ir-lite     │
├─fs-sampler       ├─fs-dmx-pro       └─Enttec DMX USB
├─ambi-a_ir        │  (Docker)           (DMX bridge)
└─AmbiIRverb       │
  (Plugin)         └─
```

### Communication Protocols

1. **REST API** (HTTP)
   - Command/control
   - Configuration
   - Status queries
   - File transfer

2. **WebSocket** (WS)
   - Real-time state updates
   - Event streaming
   - Bidirectional messaging
   - Low-latency control

3. **MIDI** (Virtual Ports)
   - Note on/off
   - CC messages
   - Clock/transport
   - SysEx (for specific hardware)

4. **OSC** (UDP)
   - Alternative to REST for real-time control
   - Supported by fs-cos-vis, fs-dmx-pro
   - Low-latency parameter changes

5. **Audio Loopback** (Virtual Audio Device)
   - Share audio between apps
   - macOS: BlackHole, Loopback, or native aggregate device
   - Linux: JACK, PulseAudio

---

## Integration Priorities

### Phase 1: Foundation (Months 1-2)
**Priority**: Infrastructure, Python tools, Dashboard UI

1. **Integration Layer**
   - REST API framework
   - WebSocket server
   - MIDI router service
   - Audio router service

2. **Python Tools** (Native Integration)
   - ✅ ambi-ir-lite → Import as module
   - ✅ gateway-synth → Run as subprocess, REST API wrapper
   - ⚠️ neural-mix → Complex, Electron app, Phase 2

3. **Dashboard UI**
   - ✅ Modernize dashboard (from UI audit)
   - ✅ Add module panels for integrated tools
   - ✅ Real-time status widgets

### Phase 2: macOS Apps (Months 3-5)
**Priority**: Lighting, MIDI controllers, samplers

4. **hue-dmx** (Process Integration)
   - Run as separate macOS app
   - REST API for scene control
   - WebSocket for fixture status
   - Dashboard panel: Scene browser, fixture grid

5. **MicroFreakEditor** (Process Integration)
   - Run as separate macOS app
   - MIDI routing via virtual ports
   - REST API for preset loading
   - Dashboard panel: Parameter monitor, preset browser

6. **fs-sampler** (Process Integration)
   - Run as separate JUCE app
   - Audio routing via loopback
   - REST API for pad control
   - Dashboard panel: Pad grid, sample browser

### Phase 3: Advanced Tools (Months 6-8)
**Priority**: Visualization, synthesis, DMX

7. **fs-cos-vis** (Process Integration)
   - Run as standalone macOS app
   - OSC/WebSocket for control
   - Audio sharing via loopback
   - Dashboard panel: Scene browser, cue list, DMX patch

8. **gateway-synth** (Enhanced Integration)
   - Upgrade from subprocess to full app
   - REST API for real-time control
   - Dashboard panel: Layer editor, modulation matrix

9. **fs-dmx-pro** (Docker Integration)
   - Run Flask backend as Docker container
   - REST API + WebSocket
   - Dashboard panel: DMX universe viewer, sequence browser

### Phase 4: Hardware & Plugins (Months 9-12)
**Priority**: Embedded hardware, audio plugins, spatial audio

10. **m5-midi-chords** (Bridge Integration)
    - MIDI bridge (USB or BLE)
    - REST API for configuration
    - Dashboard panel: Chord palette, sequencer grid

11. **AmbiIRverb** (Plugin Integration)
    - Build VST3/AU plugin
    - Scan and catalog in plugin inventory
    - Dashboard panel: Preset browser, IR selector

12. **ambi-a_ir** (Advanced Integration)
    - Run as macOS app
    - REST API for IR capture/processing
    - Dashboard panel: IR browser, 3D visualization

### Phase 5: AI & Advanced Features (Months 13-15)
**Priority**: AI mixing, advanced stem separation

13. **neural-mix** (Full Integration)
    - Run Electron app
    - REST API + MCP server
    - Dashboard panel: Stem player, separation queue, AI assistant

---

## Success Metrics

### Integration Success Criteria

1. **Connectivity**: All 11 projects discoverable and controllable from FS-OS dashboard
2. **Real-time**: <50ms latency for MIDI/OSC control, <100ms for REST API
3. **Stability**: 99%+ uptime for integration layer, graceful degradation on app crash
4. **Usability**: Single-click launch from dashboard, auto-discovery of apps/hardware
5. **State Sync**: Dashboard reflects actual app state within 200ms
6. **Performance**: <5% CPU overhead for integration layer, <100MB RAM baseline

### User Experience Targets

1. **Discoverability**: "What can I do?" → Dashboard shows all available modules with status
2. **Simplicity**: "Control lighting" → One click to open hue-dmx/fs-cos-vis panel
3. **Power**: "Sync everything to BPM" → One toggle to sync all apps to Music Intelligence tempo
4. **Reliability**: "It just works" → Apps auto-launch, auto-reconnect, graceful error handling
5. **Flexibility**: "I want MIDI from M5Stack to MicroFreak" → Drag-and-drop MIDI routing

---

## Next Steps

### Immediate Actions (This Session)
1. ✅ Extract and analyze all 11 repositories
2. ✅ Document technology stacks and architectures
3. ⏳ Create integration architecture document (this document)
4. ⏳ Update external projects roadmap with actual implementation details
5. ⏳ Commit analysis to repository

### Short-term (Next Session)
1. Begin Phase 1 implementation (Integration Layer)
2. Integrate ambi-ir-lite and gateway-synth (easiest targets)
3. Create dashboard panels for integrated tools
4. Test REST API and WebSocket communication

### Medium-term (Weeks 1-4)
1. Complete Phase 1 (Python tools + Dashboard)
2. Begin Phase 2 (macOS apps: hue-dmx, MicroFreakEditor, fs-sampler)
3. Implement MIDI router and audio router services
4. Test end-to-end integration

### Long-term (Months 1-15)
1. Execute full 5-phase integration roadmap
2. Continuous testing and refinement
3. User documentation and tutorials
4. Commercial licensing and distribution planning

---

## Conclusion

The 11 external projects represent a comprehensive ecosystem of tools spanning lighting control, audio processing, synthesis, sampling, spatial audio, and hardware control. Integration is feasible but requires a phased, multi-tier approach:

- **Tier 1** (Native): Python modules imported directly
- **Tier 2** (Process): macOS apps with REST API + WebSocket
- **Tier 3** (Bridge): Hardware with MIDI/OSC bridges
- **Tier 4** (Plugin): VST/AU plugins via standard hosting

The hub-and-spoke architecture with a central integration layer provides flexibility, scalability, and graceful degradation. Success depends on robust communication protocols, state synchronization, and a user-friendly dashboard.

**Estimated Timeline**: 15 months for full integration (all 11 projects)

**Estimated Effort**: 3-4 engineer-months per project (average), ~40-50 engineer-months total

**Recommended Approach**: Start with Python tools (Phase 1), then macOS apps (Phase 2), then advanced tools (Phase 3), then hardware/plugins (Phase 4), then AI features (Phase 5).

---

## Files Created

1. **This document**: `Cursor Docs/integrations/external-projects-analysis.md`
2. **Extracted repositories**: `/home/ubuntu/.cursor/projects/workspace/uploads/extracted/`

---

## Status

✅ **Repository Analysis: COMPLETE**  
⏳ **Integration Architecture: DOCUMENTED**  
⏳ **Roadmap Update: PENDING**  
⏳ **Implementation: READY TO BEGIN**
