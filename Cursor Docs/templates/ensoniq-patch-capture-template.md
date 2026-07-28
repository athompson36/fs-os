# Ensoniq patch capture template — Flyover Studio OS

Template for documenting **Ensoniq VFX-SD** (or other Ensoniq synth) patches with sonic character, parameter settings, and performance notes.

---

## Patch identity

**Patch name:** TBD  
**Bank / location:** TBD (e.g., Bank 0, Patch 01; or custom bank name from disk)  
**Source disk:** TBD (HFE filename or factory preset; see `vfx-sd-disk-manifest.md`)  
**Author / programmer:** TBD (factory, third-party, or your name)

---

## Device information

**Device:** Ensoniq VFX-SD (HW-017)  
**MIDI channel:** **9** (primary; additional layers on 9–12 if multitimbral; see `midi-device-layout.md`)  
**Connection:** USB (via Roland UM-1, HW-014) → Computer  
**Firmware version:** TBD (check VFX-SD info screen)

---

## Sonic character

**Category:** TBD (e.g., Pad, Lead, Bass, Keys, Strings, Brass, FX, Drums, Multi)

**Tonal description:** TBD (describe the sound: warm analog pad, bright digital bell, fat bass, glassy FM keys, metallic percussive hit, etc.)

**Sonic references:** TBD (what does it remind you of? Artist, album, synth model, or sound design style?)

**Use case:** TBD (where would you use this? Background pad, lead melody, hook sound, transition FX, rhythmic stab, etc.)

---

## Oscillator / waveform configuration

**Wave 1:**
- Waveform: TBD (sawtooth, square, triangle, sine, complex, sampled, wavetable, etc.)
- Octave: TBD (e.g., 16', 8', 4', 2')
- Level: TBD (0–99 or dB)
- Detune / Fine: TBD (cents)

**Wave 2:**
- Waveform: TBD
- Octave: TBD
- Level: TBD
- Detune / Fine: TBD

**Wave 3 (if applicable):**
- Waveform: TBD
- Octave: TBD
- Level: TBD
- Detune / Fine: TBD

**Wave mix / balance:** TBD (how are waves blended? Equal mix, Wave 1 dominant, crossfade, etc.)

**Sync / modulation:** TBD (is oscillator sync enabled? Hard sync, soft sync, ring modulation, etc.)

---

## Filter configuration

**Filter type:** TBD (low-pass, high-pass, band-pass, band-reject, multi-mode, formant, etc.)

**Filter model / algorithm:** TBD (analog emulation, digital, resonant, etc.; check VFX-SD manual for filter types)

**Cutoff frequency:** TBD (Hz or parameter value 0–99)

**Resonance / Q:** TBD (0–99 or feedback amount)

**Filter envelope amount:** TBD (how much does the envelope modulate cutoff? Positive or negative modulation?)

**Filter tracking / keyboard follow:** TBD (does cutoff follow pitch? Full, half, none?)

**Filter velocity sensitivity:** TBD (does velocity affect cutoff or resonance?)

---

## Amplitude envelope (AMP ENV)

**Attack:** TBD (ms or parameter value; how fast does sound fade in?)

**Decay:** TBD (ms; how fast does sound drop to sustain level?)

**Sustain:** TBD (level 0–99; held level while key is pressed)

**Release:** TBD (ms; how fast does sound fade after key release?)

**Envelope curve:** TBD (linear, exponential, logarithmic, etc.; check VFX-SD manual)

---

## Filter envelope (FILTER ENV)

**Attack:** TBD (ms or parameter value)

**Decay:** TBD (ms)

**Sustain:** TBD (level 0–99)

**Release:** TBD (ms)

**Envelope depth:** TBD (how much does this envelope modulate filter cutoff? Positive or negative?)

**Velocity sensitivity:** TBD (does velocity affect envelope amount or speed?)

---

## LFO (Low Frequency Oscillator)

**LFO 1:**
- Waveform: TBD (sine, triangle, square, sawtooth, random/sample-hold, etc.)
- Speed / Rate: TBD (Hz or parameter value)
- Depth / Amount: TBD (0–99)
- Destination: TBD (pitch, filter cutoff, amplitude, wave mix, pan, etc.)
- Sync: TBD (free-running, key sync, tempo sync)

**LFO 2 (if applicable):**
- Waveform: TBD
- Speed / Rate: TBD
- Depth / Amount: TBD
- Destination: TBD
- Sync: TBD

**Modulation matrix:** TBD (any additional LFO routings or modulation sources? Mod wheel, aftertouch, velocity, etc.)

---

## Effects (on-board FX)

**Effect 1:**
- Type: TBD (reverb, delay, chorus, flanger, phaser, distortion, EQ, etc.)
- Settings: TBD (mix, time, feedback, depth, rate, etc.)

**Effect 2 (if applicable):**
- Type: TBD
- Settings: TBD

**Effect 3 (if applicable):**
- Type: TBD
- Settings: TBD

**Effects routing:** TBD (serial, parallel, pre/post filter, etc.)

**Wet/Dry mix:** TBD (global FX mix level)

---

## Performance controls

**Mod wheel (CC1):** TBD (what does mod wheel control? Vibrato depth, filter cutoff, FX mix, etc.)

**Aftertouch (Channel Pressure):** TBD (vibrato, filter, amplitude, FX, none)

**Velocity response:** TBD (how does the patch respond to velocity? Filter brightness, amplitude, envelope speed, etc.)

**Pitch bend range:** TBD (semitones up/down; e.g., +2/-2, +12/-12, etc.)

**Expression pedal (CC11):** TBD (if assigned; volume, filter, FX mix, etc.)

**Sustain pedal (CC64):** TBD (normal sustain, or custom assignment?)

---

## Multitimbral / layering (if applicable)

**Layer structure:** TBD (is this a single-layer sound, or multi-layered? E.g., Layer 1 = pad, Layer 2 = bell attack)

**MIDI channel per layer:** TBD (VFX-SD supports multitimbral; document channels 9–12 if using multiple layers)

**Split / zone:** TBD (keyboard split? E.g., bass on lower keys, lead on upper keys)

**Crossfade / velocity split:** TBD (do layers crossfade based on velocity or key range?)

---

## Parameter sweet spots

**Key range:** TBD (what is the optimal playing range? Low bass notes, mid-range chords, high melody, full keyboard?)

**Velocity sweet spot:** TBD (does the patch sound best with soft, medium, or hard velocity? Any dead zones?)

**Mod wheel sweet spot:** TBD (where should mod wheel sit for typical use? Zero, 50%, full?)

**Volume / level:** TBD (is the patch too loud or too quiet? Adjust output level?)

**Playing style:** TBD (short stabs, sustained pads, legato leads, staccato keys, etc.)

---

## MIDI / SysEx notes

**Program Change (PC) number:** TBD (for DAW or MIDI controller recall)

**SysEx backup:** TBD (have you dumped this patch to `.syx` file? If so, filename: `<patch-name>.syx`)

**SysEx backup location:** `Ensoniq/ensoniq-vfx-sd/SysEx Backups/` (recommended; see `gotek-workflow.md`)

**MIDI CC assignments:** TBD (any custom CC assignments beyond standard mod wheel / aftertouch / sustain?)

---

## Sonic goals / design intent

**What were you going for?** TBD (describe the design goal: cinematic pad, punchy bass, vintage analog lead, bell texture, percussive hit, ambient wash, etc.)

**Did it work?** TBD (yes / no / close but needs tweaking)

**What would you change?** TBD (more brightness, less resonance, shorter decay, more chorus, etc.)

---

## Usage examples

**Songs using this patch:** TBD (list projects or songs where you've used this sound)

**Musical context:** TBD (intro pad, verse lead, chorus stab, bridge breakdown, outro ambient wash, etc.)

**DAW integration notes:** TBD (Studio One External Instrument setup, Maschine MIDI out routing, etc.; see `midi-device-layout.md`)

---

## Version history

| Date | Version | Changes | Author |
|------|---------|---------|--------|
| TBD | 1.0 | Initial capture | TBD |
| | | | |

---

## Related documentation

- **VFX-SD disk manifest:** `Cursor Docs/inventories/vfx-sd-disk-manifest.md`
- **Gotek workflow:** `Cursor Docs/workflows/gotek-workflow.md` (loading disks, SysEx backup)
- **Ensoniq context:** `Cursor Docs/context/ensoniq-context.md`
- **Ensoniq rules:** `Cursor Docs/context/rules/07-ensoniq-archival-media.md`
- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md` (HW-017: VFX-SD; HW-014: UM-1)
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md` (VFX-SD on MIDI ch 9)
- **Manuals reference:** `Cursor Docs/inventories/manuals-reference.md` (VFX-SD manual, MIDI implementation)

---

## Notes / ideas

**Future edits:** TBD  
**Inspired by:** TBD  
**Collaborator notes:** TBD

---

*This template supports Sound Design mode for Ensoniq VFX-SD. Treat this as a living document — update as you tweak the patch or discover new performance techniques.*
