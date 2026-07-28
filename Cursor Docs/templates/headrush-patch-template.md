# HeadRush patch note template — Flyover Studio OS

Template for documenting **HeadRush Core** amp/FX patches with signal flow, tonal goals, and performance notes.

---

## Patch name

**Name:** TBD  
**Rig number:** TBD (if stored on HeadRush)  
**Scene assignments:** TBD (if patch uses scenes for switching within the rig)

---

## Purpose / use case

**Instrument:** Guitar / Bass / Other  
**Musical context:** TBD (e.g., lead guitar for West Coast funk; bass for line-dance groove; clean rhythm for Americana ballad)  
**Performance context:** Live / Studio / Both

---

## Tonal goal

**Sonic intent:** TBD (describe the sound you're chasing: warm clean, edge-of-breakup crunch, hi-gain saturated lead, vintage tweed, modern high-gain, scooped metal, etc.)

**Reference sounds:** TBD (artists, albums, or songs that inspired this patch)

---

## Signal flow

Use this format to document the complete DSP chain on HeadRush Core:

```
Input → [Block 1] → [Block 2] → [Block 3] → ... → Output
```

### Standard signal flow order (recommended)

```
Input → Dynamics (Gate/Comp) → Drive → Amp → Cab/IR → Modulation → Delay → Reverb → Output
```

**Actual signal flow for this patch:**

```
TBD
```

**Notes:**
- Parallel paths (if using HeadRush dual-path routing): TBD
- FX loop inserts: TBD
- Wet/dry mix points: TBD

---

## Block-by-block details

### Input

- **Input gain:** TBD (dB or %)
- **Hi-Z / Line:** TBD (Hi-Z for guitar/bass; Line for synth/line-level)
- **Tuning:** Standard / Drop-D / Half-step-down / Other: TBD

### Dynamics (Gate / Compressor)

- **Gate:**
  - Threshold: TBD
  - Attack/Release: TBD
  - Purpose: TBD (noise gate for high-gain; transient shaper; off)
- **Compressor:**
  - Model: TBD (e.g., Optical, FET, VCA, Studio, etc.)
  - Ratio: TBD
  - Threshold: TBD
  - Attack/Release: TBD
  - Purpose: TBD (sustain, leveling, fattening, off)

### Drive / Distortion

- **Drive model:** TBD (e.g., Tube Screamer, Klon, OD-1, Fuzz Face, RAT, Boost, etc.)
- **Gain:** TBD
- **Tone:** TBD
- **Level / Output:** TBD
- **Purpose:** TBD (clean boost into amp, classic overdrive, heavy distortion, off)

### Amp

- **Amp model:** TBD (e.g., Fender Deluxe Reverb, Marshall JCM800, Vox AC30, Mesa Dual Rectifier, Ampeg SVT, etc.)
- **Gain:** TBD
- **Bass / Mid / Treble:** TBD
- **Presence / Resonance:** TBD (if available on model)
- **Master volume:** TBD
- **Channel:** Clean / Crunch / Lead / Other: TBD
- **Purpose:** TBD (core tone source, pushed clean, saturated lead, etc.)

### Cab / IR (Impulse Response)

- **Cab model:** TBD (e.g., 1x12 open-back, 2x12 closed-back, 4x12 Marshall, 8x10 Ampeg, etc.)
- **Mic placement:** TBD (on-axis, off-axis, room mic, blend)
- **IR file (if custom):** TBD (filename or source if using third-party IR)
- **Mix:** TBD (% wet/dry if blending multiple cabs or no-cab tone)
- **Purpose:** TBD (speaker response, room tone, direct tone)

### Modulation

- **Effect type:** Chorus / Flanger / Phaser / Tremolo / Vibe / Rotary / Other: TBD
- **Model:** TBD (e.g., CE-1 Chorus, BF-2 Flanger, Phase 90, etc.)
- **Speed / Rate:** TBD
- **Depth / Intensity:** TBD
- **Mix:** TBD (% wet/dry)
- **Purpose:** TBD (shimmer, movement, vintage vibe, off)

### Delay

- **Delay type:** Digital / Analog / Tape / Reverse / Ping-Pong / Other: TBD
- **Model:** TBD (e.g., Memory Man, Echoplex, DM-2, etc.)
- **Time:** TBD (ms or note value: 1/4, dotted 1/8, etc.)
- **Feedback / Repeats:** TBD
- **Mix:** TBD (% wet/dry)
- **Tone / Filter:** TBD (if available)
- **Tempo sync:** On / Off (if using tempo-synced delay)
- **Purpose:** TBD (rhythmic delay, ambient wash, slapback, off)

### Reverb

- **Reverb type:** Room / Hall / Plate / Spring / Shimmer / Other: TBD
- **Model:** TBD (e.g., Spring Tank, Lexicon Hall, Plate 140, etc.)
- **Decay / Size:** TBD
- **Mix:** TBD (% wet/dry)
- **Pre-delay:** TBD (ms; if available)
- **Tone / Damping:** TBD (if available)
- **Purpose:** TBD (room ambience, large space, vintage spring, off)

### Output

- **Output level:** TBD (dB or %)
- **Global EQ:** TBD (if using HeadRush global EQ; note bass/mid/treble settings)
- **Limiter / Master comp:** TBD (on/off; threshold if on)

---

## Gain staging notes

**Input gain sweet spot:** TBD (dB; set so input meter peaks at ~-6dB for clean tones, ~0dB for drive tones)  
**Drive → Amp interaction:** TBD (drive level pushes amp into breakup; or drive is clean boost; or drive is primary gain source)  
**Output level consistency:** TBD (patch output level should match other patches; check with meter or A/B test)

**Clipping / headroom notes:** TBD (any blocks clipping? Reduce gain if red lights on meters)

---

## Control assignments

**Footswitches:**
- FS1: TBD (e.g., Drive on/off, Scene 1, Tap Tempo)
- FS2: TBD
- FS3: TBD
- FS4: TBD
- FS5: TBD
- FS6: TBD

**Expression pedal:** TBD (e.g., Wah, Volume, Delay Mix, Drive Gain)

**MIDI Program Change:** TBD (MIDI ch 15; PC number: TBD) — see `midi-device-layout.md` for studio MIDI setup

---

## Performance notes

### Sweet spots

- **Knob positions (if analog-style controls):** TBD (e.g., "Amp gain at 11 o'clock; drive tone at 2 o'clock")
- **Touch sensitivity:** TBD (how does the patch respond to picking dynamics? Volume knob on guitar?)
- **Feedback notes:** TBD (does the patch self-oscillate or feedback at high volume? Usable or problematic?)

### Alternate tonal branches

**Clean variation:** TBD (footswitch to bypass drive; or scene change to clean amp channel)  
**Boost for solos:** TBD (footswitch to increase drive or delay mix; or scene change to lead channel)  
**Ambient wash:** TBD (expression pedal up for reverb/delay; or scene change to ambient texture)

---

## Instrument assumptions

**Guitar:** TBD (e.g., Telecaster / Stratocaster / Les Paul / Hollowbody / Other)  
**Pickup selection:** TBD (neck / middle / bridge / humbucker / single-coil)  
**Tuning:** TBD (standard / drop-D / half-step-down / other)  
**Strings:** TBD (gauge; e.g., 10-46 for guitar, 45-105 for bass)

**Bass:** TBD (e.g., Precision / Jazz / active / passive / 4-string / 5-string)  
**EQ / Tone settings on instrument:** TBD (passive tone rolled off; active EQ flat; etc.)

---

## Studio vs live considerations

### For studio use:

- **Direct tone:** TBD (no cab/IR; use direct amp tone for parallel processing in DAW)
- **IR options:** TBD (swap cab for studio IRs; blend multiple IRs)
- **Double-tracking:** TBD (duplicate patch with slight variation for stereo spread)
- **CPU / DSP caution:** TBD (patch uses heavy blocks; may need to freeze or bounce if CPU spikes)

### For live use:

- **Reliability:** TBD (patch tested at volume; no unexpected noise or clipping)
- **Footswitch needs:** TBD (what needs to be accessible mid-song?)
- **Scene vs patch switching:** TBD (use scenes for within-song changes; patches for song-to-song)
- **Monitor mix:** TBD (does patch need EQ adjustment for stage monitors vs FOH?)

---

## MIDI integration

**MIDI channel:** **15** (per studio layout; see `midi-device-layout.md`)  
**Program Change (PC) number:** TBD (for DAW or MIDI controller recall)  
**Control Change (CC) assignments:** TBD (e.g., CC7 = Volume, CC11 = Expression)

**DAW integration (Studio One):**
- Create MIDI track → Output: Quantum MIDI Out, ch 15
- Insert PC message at song start to recall patch: `PC <number>`
- Automate CC messages for real-time parameter changes (e.g., delay mix, reverb decay)

---

## Version history

| Date | Version | Changes | Author |
|------|---------|---------|--------|
| TBD | 1.0 | Initial patch creation | TBD |
| | | | |

---

## Related documentation

- **HeadRush context:** `Cursor Docs/context/headrush-context.md`
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md` (HeadRush Core on MIDI ch 15)
- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md` (HW-016: HeadRush Core)
- **Cable inventory:** `Cursor Docs/inventories/cable-inventory.md` (MIDI-002: Quantum → HeadRush)
- **Manuals reference:** `Cursor Docs/inventories/manuals-reference.md` (HeadRush Core manual, MIDI implementation)

---

## Notes / ideas

**Future tweaks:** TBD  
**Inspired by:** TBD  
**Songs using this patch:** TBD

---

*This template supports Sound Design mode for HeadRush Core. Follow signal-flow-first thinking: input → dynamics → drive → amp → cab/IR → modulation → delay → reverb → output.*
