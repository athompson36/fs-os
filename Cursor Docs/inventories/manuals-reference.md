# Manuals & Reference Documentation — Flyover Studio OS

Official user manuals, MIDI implementation charts, and reference URLs for all studio hardware and key software. Updated **2026-07-28**.

---

## Hardware Manuals

### HW-001 — Zynthian V4

| Resource | URL |
|----------|-----|
| User Guide (Oram — current stable) | https://wiki.zynthian.org/index.php/Zynthian_UI_User%27s_Guide_-_Oram |
| User Guide (Vangelis — development) | https://wiki.zynthian.org/index.php/Zynthian_UI_User%27s_Guide_-_Vangelis |
| Legacy V1/V4 Guide | https://wiki.zynthian.org/index.php/Zynthian_UI_User_Guide_-_V1/V4 |
| Users Guide Index | https://wiki.zynthian.org/index.php/Zynthian_Users_Guide |
| ZynSeq (Step Sequencer) Guide | wiki — linked from Users Guide index |
| Web Configuration Guide | wiki — linked from Users Guide index |
| MOD-UI Guide | wiki — linked from Users Guide index |
| Forum / Community | https://discourse.zynthian.org/ |
| GitHub | https://github.com/zynthian |

**Format:** Wiki-based (no static PDF). **Current OS:** Oram (stable, Sep 2024+). **V4 interface:** 4 encoders, 4 buttons, 3.5" resistive touch.

---

### HW-002–008 — Joué Play + Pro Option + Overlays

| Resource | URL |
|----------|-----|
| Joué Play User Guide (PDF) | Available from https://jouemusic.us/pages/faq (download link) |
| Pro Option User Guide (PDF) | https://jouemusic.us/s/files/1/0097/6076/8047/files/Pro_Option_User_Guide_f6c9d06c-c621-4668-86a2-da9138c6bb5b_v-1653638655.pdf |
| Instrument / Pad Guide | https://jouemusic.us/pages/instrument-guide |
| Audio Pad Guide | https://jouemusic.us/pages/new-audio-pad |
| Pro Option Product Page | https://jouemusic.us/products/joue-play-pro-option |
| Pro Option Guide Page | https://www.jouemusic.us/pages/pro-option-guide |
| Joué Editor (Windows) | https://downloads.jouemusic.us/editor/windows |
| Joué Editor (macOS) | https://downloads.jouemusic.us/editor/macos |
| Local PDF | `Joue/Joue_Play_User_Guide.pdf` (gitignored binary) |

**MIDI architecture (Pro Editor):** Per-zone MIDI channel, note range, velocity curve. CC assignments for ribbons/bubbles/effect areas. MPE optional (channel ranges 1–16, 1–8, 9–16). Transport buttons can send notes, PC, CC, pitch.

**Key CC:** CC74 (filter cutoff) default on Y-axis — may conflict with Zynthian engines.

---

### HW-009 — Native Instruments Maschine Studio

| Resource | URL |
|----------|-----|
| Maschine 2.0 Studio Manual (PDF, 981 pages) | https://www.samplekings.com/pdfs/MASCHINE%202.0%20STUDIO%20Manual_English.pdf |
| Online Manual (paginated) | https://www.manuals.co.uk/native-instruments/maschine-studio/manual |
| NI Support | https://support.native-instruments.com/ |

**MIDI setup:** Preferences → MIDI page. **Ports:** 1x MIDI IN, 3x MIDI OUT (5-pin DIN) on rear panel. **Sync:** Master (Send Clock) or Slave (Receive Clock). **Routing:** Per-Sound MIDI output dest + channel. **Controller mode:** Proprietary NI protocol (not generic MIDI).

---

### HW-010 — PreSonus FaderPort 16

| Resource | URL |
|----------|-----|
| Owner's Manual (PDF) | https://ats.emory.edu/_includes/documents/studios/manuals/FaderPort-16-8_OwnersManual_EN_V3_19042019.pdf |
| Quick Start Guide (PDF) | https://shop.ccisolutions.com/StoreFront/jsp/pdf/PRE-FADERPORT8_quickStart.pdf |
| Product Page | https://intl.presonus.com/products/faderport-16-daw-controller |
| PreSonus Support Docs | https://www.presonus.com/pages/support-documents-downloads |

**Protocol:** HUI or MCU (selected at boot). **Not musical MIDI** — DAW control surface only. **Setup:** Studio One → External Devices → Add → PreSonus FaderPort 16. Class-compliant USB. Requires Universal Control firmware update.

---

### HW-011 — Behringer Poly D

| Resource | URL |
|----------|-----|
| Quick Start Manual (PDF, 85 pages) | https://www.manualslib.com/manual/3194038/Behringer-Poly-D.html |
| Ctrlr Panel (Sunny Synths) | https://www.sunnysynths.com/behringer-poly-d |
| Ctrlr Panel Docs (PDF) | https://www.sunnysynths.com/_files/ugd/48bb89_09eda683d71543989882b8c175ec53d1.pdf |

**MIDI notes:** Does **not** support CC/NRPN for synthesis parameters. Global settings via SysEx only (SysEx header: `F0 00 20 32 00 01 0C`). Use Behringer Synthtool app or SysEx commands to set MIDI channel, transpose, pitch bend range. USB class-compliant MIDI.

**SysEx examples:**
- Set MIDI channel (TX=3, RX=4): `F0 00 20 32 00 01 0C 00 0E 01 03 04 F7`
- Set MIDI IN Transpose (+1 octave): `F0 00 20 32 00 01 0C 00 0F 18 F7`

---

### HW-012 — Arturia Beatstep Pro

| Resource | URL |
|----------|-----|
| User Manual v2.0 (PDF) | https://downloads.arturia.com/products/beatstep-pro/manual/beatstep-pro_Manual_2_0_EN.pdf |
| User Manual v1.3 (PDF) | https://downloads.arturia.com/products/beatstep-pro/manual/BeatStepPro_Manual_1_3_0_EN.pdf |
| Tips & Tricks (FAQ) | https://support.arturia.com/hc/en-us/articles/4405741353362-BeatStep-Pro-Tips-Tricks |
| Product Page | https://www.arturia.com/products/hybrid-synths/beatstep-pro/details |

**MIDI defaults:** Seq1 ch1, Seq2 ch2, Drum ch10. **Studio config:** Seq1→ch11, Seq2→ch12, Drum→ch13. USB + DIN simultaneous output by default — filter in DAW or disable USB MIDI output via MIDI Control Center. **Remote control:** Song Select (`F3 XX`), Bank (`BY XX`), Pattern (`CY XX`).

---

### HW-013 — Arturia MicroFreak

| Resource | URL |
|----------|-----|
| User Manual v5.0.1 (PDF) | https://downloads.arturia.net/products/microfreak/manual/microfreak_Manual_5_0_1_EN.pdf |
| MIDI Implementation Chart (FAQ) | https://support.arturia.com/hc/en-us/articles/4405748052626-MicroFreak-General-Questions |
| MIDI Implementation (standalone) | https://www.docdroid.net/file/download/oGgrmUD/microfreak-midi-implementation-pdf.pdf |

**Key MIDI CCs:** Glide (CC5), Type (CC9), Wave (CC10), Timbre (CC12), Shape (CC13), Cutoff (CC23), Resonance (CC83), Cycling Env Rise/Fall/Hold/Amount (CC102/103/28/24), Envelope Attack/Decay/Sustain (CC105/106/29), ARP/SEQ Rate (CC91/92), LFO Rate (CC93/94), Hold (CC64), Spice (CC2). **Does NOT respond to CC7 (volume).**

**Presets:** Bank 1 (1–128) via Program Change, Bank 2 (129–256) via PC Bank 2.

---

### HW-014 — Roland UM-1

| Resource | URL |
|----------|-----|
| Owner's Manual (PDF) | https://static.roland.com/assets/media/pdf/UM-1_OM.pdf |
| Product Page | https://www.roland.com/us/products/um-1/ |
| Support Page | https://www.roland.com/us/support/by_product/um-1/owners_manuals/ |

**Specs:** 1-in/1-out (16 channels) USB-to-MIDI interface cable. Bus-powered. USB indicator lights when connected and ready. **Studio use:** USB ↔ DIN for Ensoniq VFX-SD bidirectional MIDI + SysEx.

---

### HW-015 — PreSonus Quantum (Audio Interface)

| Resource | URL |
|----------|-----|
| Owner's Manual (PDF) | https://pae-web.presonusmusic.com/downloads/products/pdf/Quantum-series_Owners_Manual_EN_12102020.pdf |
| ManualsLib | https://www.manualslib.com/manual/2804313/Presonus-Quantum-Series.html |
| PreSonus Support | https://www.presonus.com/pages/support-documents-downloads |

**MIDI:** 5-pin DIN MIDI I/O on rear panel. MIDI Out routes to HeadRush Core (ch15). **Preamp MIDI control:** Trim = CC#7 per preamp channel, Phantom power = CC#14 (0–63 on, 64–127 off). MIDI control modes: Internal Only, External Only, Enabled, Disabled.

---

### HW-016 — HeadRush Core

| Resource | URL |
|----------|-----|
| User Guide v4.0.0 (PDF) | https://cdn.inmusicbrands.com/HeadRush/FW/4/Finalized%20User%20Guides/HeadRush%20Core%20-%20User%20Guide%20-%20v4.0.0.pdf |
| ManualsLib | https://www.manualslib.com/manual/3689446/Headrush-Core.html |
| FAQ | https://support.headrushfx.com/en/support/solutions/articles/69000844379-headrush-core-frequently-asked-questions |

**MIDI CC chart:**

| CC# | Action | CC# | Action |
|-----|--------|-----|--------|
| 01 | Expression Pedal | 75–88 | Block 1–14 Toggle ON/OFF |
| 49–53 | Footswitch 1–5 | 89 | MIC Dry Out Toggle |
| 64 | Tap Tempo | 102–114 | Practice Tool Controls |
| 65–74 | Looper Controls | 115 | Metronome On |

**Program Change:** Rig recall via PC (0–127). Global Settings → MIDI → channel (1–16 or Omni), Prog Change send/receive, MIDI Thru, Receive Clock. **Ports:** 5-pin DIN MIDI I/O + USB-A (class-compliant). USB-B for computer audio (6 in / 4 out).

---

### HW-017 — Ensoniq VFX-SD

| Resource | URL |
|----------|-----|
| Owner's Manual (PDF) | https://www.synthmanuals.com/manuals/ensoniq/vfx-sd/owners_manual/vfxsdownersmanual.pdf |
| User Manual (258 pages, ManualsLib) | https://www.manualslib.com/products/Ensoniq-Vfx-Sd-4027987.html |
| Service Manual (48 pages, ManualsLib) | via ManualsLib |
| MIDI Spec Discussion | https://gearspace.com/board/electronic-music-instruments-and-electronic-music-production/1207457-ensoniq-vfx-sd-v2-10-midi-spec-sysex-documentation.html |

**MIDI:** Multitimbral — receives on up to 12 MIDI channels. Primary ch9 in studio map. SysEx for bulk program/preset dumps, parameter changes. Sequencer data format partially documented (v2.10). **SysEx header:** Appendix A of Musician's Manual. **Immutable asset policy** per Ensoniq rules.

---

### HW-018 — Plinky

| Resource | URL |
|----------|-----|
| Manual (web) | https://plinkysynth.com/docs/manual/ |
| MIDI Reference (web) | https://plinkysynth.com/docs/midi/ |
| MIDI CC/NRPN Guide | https://midi.guide/d/plinky/plinky/ |
| Expander Manual | https://plinkysynth.com/docs/expander-manual/ |

**MIDI:** 8-voice polyphonic. USB MIDI port name: `plinkysynth`. Default ch1 (configurable 1–16). Polyphonic aftertouch output. Finger position CC 32–39, pressure CC 40–47.

**Key input CCs:** Shape (13), Distortion (4), Pitch (9), Interval (14), Noise (2), Glide (5), Resonance (71), Arp on/off (102), Arp order (103), Seq on/off (108), Pattern (83), Delay send (94), Mod A rate/depth/offset (24/25/26), Mod B rate/depth (27/28).

**TRS MIDI:** Input accepts Type A or B. Output is Type A (Korg).

---

## Software Reference

### PreSonus Studio One

| Resource | URL |
|----------|-----|
| Documentation | https://www.presonus.com/pages/support-documents-downloads |
| External Devices setup | Owner's Manual → External Devices chapter |

### Native Instruments Maschine 3

| Resource | URL |
|----------|-----|
| Software Manual | Installed with Maschine 3; also see HW-009 manual above |

### Guitar Pro 8

| Resource | URL |
|----------|-----|
| Official Site | https://www.guitar-pro.com/ |
| Context | `Cursor Docs/context/guitar-pro-midi-context.md` |
| Export Workflow | `Cursor Docs/workflows/guitar-pro-8-midi-export.md` |

### Native Instruments Traktor

| Resource | URL |
|----------|-----|
| Controller Mapping Schema | `tools/traktor-library/controller-mapping.schema.json` |
| S2 MK1 Example Mapping | `tools/traktor-library/s2-mk1-transition-map.example.json` |
| Traktor Tool README | `tools/traktor-library/README.md` |

---

## Cross-references

- Hardware inventory: `Cursor Docs/inventories/hardware-inventory.md`
- MIDI device layout: `Cursor Docs/context/midi-device-layout.md`
- Software inventory: `Cursor Docs/inventories/software-inventory.md`
- Individual context files: `Cursor Docs/context/<device>-context.md`
