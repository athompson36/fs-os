# Plinky preset pack index — Flyover Studio OS

Master inventory of **Plinky preset banks** and **wavetable collections** at the studio. Tracks dependencies, installation requirements, and macro behavior per pack.

## Quick reference

- **Total preset packs:** 5 (Deadriot, GrainBlanc, GrainBlanc2, Meska, Meska2)
- **Total wavetable folders:** 11
- **Last update:** 2026-07-28 (initial creation)
- **Device:** Plinky / Plinky+ (hardware ID: HW-018)
- **Installation docs:** [Plinky.com/presets](https://plinkysynth.com/presets)
- **Patch editor:** [plinkysynth.github.io/editor/](https://plinkysynth.github.io/editor/)

---

## Preset packs

| Pack ID | Pack name | Author | Firmware | Preset count | Wavetable dependency | Sample dependency | Macro behavior | Focus / style | Status | Notes |
|---------|-----------|--------|----------|--------------|----------------------|-------------------| ---------------|---------------|--------|-------|
| PACK-001 | Deadriot | Deadriot (Dennis Radtke & Markus Joos) | Plinky / Plinky+ | 32 | `wavetab.uf2` (default) | None | **Knob A:** Varies per patch; **Knob B:** Varies per patch | Dark Techno, Rave, Ambient, Broken Beats; warm/wide expressive pads and arps | Active | Includes: `PRESETS.UF2`, PDF with notes/sweet spots, individual patch links. v1.0 (2025). |
| PACK-002 | GrainBlanc | Grain Blanc | Plinky / Plinky+ | 32 | `wavetab.uf2` (default) | 8 samples (Tongue drum, synths, Koto, Pacifica) — **SAMPLE0.uf2** through **SAMPLE7.uf2** | **Knob A:** Varies; **Knob B:** Reverb or variations | Ambient minimalist; shimmery leads, glassy pads, bright plucky arps | Active | First Grain Blanc pack. Includes `PRESETS.UF2`, wavetable, 8 samples, patch links. |
| PACK-003 | GrainBlanc2 ("Daylight") | Grain Blanc | Plinky / Plinky+ | 32 | `wavetab.uf2` (default) | 8 samples (Tongue drum, synths, Koto, Pacifica) — **SAMPLE0.uf2** through **SAMPLE7.uf2** | **Knob A:** Variations; **Knob B:** Reverb or variations | Ambient minimalist; light theme; shimmery leads, glassy pads, undulating soundscapes, bright arps | Active | Second Grain Blanc pack. Includes `PRESETS.UF2`, wavetable, 8 samples, patch links. |
| PACK-004 | Meska | Meska | Firmware 0.A1 (tested on 0.A2) | 32 | Default wavetable | 8 samples — **SAMPLE0.uf2** through **SAMPLE7.uf2** | **Knob A:** Master sensitivity (zero = no sound); **Knob B:** Varies per patch (some subtle, some obvious) | "Dark" side of Plinky; pitch drift, noise, bugs/glitches; each preset has sequence example | Active | From France. Firmware-dependent; glitches may change with firmware updates. Each preset includes sequence (hit play). |
| PACK-005 | Meska2 | Meska | Plinky+ / Firmware 0.3B | 32 | **`wavetab.uf2`** (10_VacuumTube_Meska from GitHub) — **REQUIRED** | 8 samples — **SAMPLE0.uf2** through **SAMPLE7.uf2** | **Knob A:** Master sensitivity (zero = no sound); **Knob B:** Varies per patch (12 o'clock = default) | Wavetable-focused; "dark" side; pitch drift, noise, bugs/glitches; each preset has sequence example | Active | Requires custom wavetable (VacuumTube_Meska). From France. Firmware-dependent. |

---

## Wavetable folders

| WT ID | Folder name | Source / author | Wavetable file | Description | Pack dependency | Status | Notes |
|-------|-------------|-----------------|----------------|-------------|-----------------|--------|-------|
| WT-001 | Wavetable_01_Original_Miunau | Miunau (Plinky default) | `wavetab.uf2` | Original Plinky factory wavetable | Deadriot, GrainBlanc, GrainBlanc2 (default) | Active | Factory wavetable; included with most packs as fallback |
| WT-002 | Wavetable_02_Additive_Harmonics | TBD | `wavetab.uf2` | Additive synthesis harmonics | TBD | Active | Available in repo; install instructions TBD |
| WT-003 | Wavetable_03_FM_Harmonics | TBD | `wavetab.uf2` | FM synthesis harmonics | TBD | Active | Available in repo |
| WT-004 | Wavetable_04_FM_Overtones | TBD | `wavetab.uf2` | FM overtones | TBD | Active | Available in repo |
| WT-005 | Wavetable_05_FM_Complex | TBD | `wavetab.uf2` | Complex FM waveforms | TBD | Active | Available in repo |
| WT-006 | Wavetable_06_Additive_Drawbar | TBD | `wavetab.uf2` | Drawbar organ-style additive | TBD | Active | Available in repo |
| WT-007 | Wavetable_07_Additive_Complex | TBD | `wavetab.uf2` | Complex additive waveforms | TBD | Active | Available in repo |
| WT-008 | Wavetable_08_Phase_Vowels | TBD | `wavetab.uf2` | Vowel formants via phase distortion | TBD | Active | Available in repo |
| WT-009 | Wavetable_09_Wavefolder_Meska | Meska | `wavetab.uf2` | Wavefolder-processed waveforms | Meska-related packs (optional) | Active | Meska's wavefolder wavetable |
| WT-010 | Wavetable_10_VacuumTube_Meska | Meska | `wavetab.uf2` | Vacuum tube saturation waveforms | **Meska2** — **REQUIRED** | Active | **Required for Meska2 pack**; included in Meska2 folder |
| WT-011 | Wavetable_11_Spectral_Triangle_Meska | Meska | `wavetab.uf2` | Spectral triangle waveforms | Meska-related packs (optional) | Active | Meska's spectral triangle wavetable |

---

## Installation workflow (standard)

Applies to all packs unless otherwise noted. See [Plinky.com/presets](https://plinkysynth.com/presets) for official instructions.

### Before you start

1. **Backup current Plinky state:** If you want to preserve your current presets/samples/wavetable, copy the entire contents of the Plinky drive to your computer **before** uploading a new pack.
2. **Unplug all cables** from Plinky (Eurorack power, audio, gate/CV).
3. **Connect USB only:** Use a single USB port; do not power from Eurorack and USB simultaneously.

### Enter USB bootloader mode

1. **Hold down the encoder** (rightmost knob on Plinky).
2. **Plug the USB cable** into your computer (while holding the encoder).
3. Plinky will appear as a **USB drive** with a **"tunnel of lights" LED effect**.

### Upload files

Upload files **one at a time**. The LEDs will flicker during each upload (this is normal). After each file completes, the "tunnel of lights" reappears.

#### File order

1. **`PRESETS.uf2`** — preset bank (32 presets)
2. **`SAMPLE0.uf2`** through **`SAMPLE7.uf2`** — 8 sample files (if the pack uses samples)
3. **`wavetab.uf2`** — wavetable file (if the pack requires a custom wavetable; see pack dependency table)

#### Important

- **Do not rename files.** Plinky expects exact filenames (`PRESETS.uf2`, `SAMPLE0.uf2`, etc.).
- **Copy one file at a time.** Wait for the "tunnel of lights" to return before dragging the next file.

### Finish

1. After all files are uploaded, the "tunnel of lights" will appear again.
2. **Press the encoder** to reset and reboot Plinky.
3. Done! Test presets; most packs include sequences per preset — hit **Play** to hear them.

---

## Pack-specific notes

### Deadriot

- **Wavetable:** Uses default (`wavetab.uf2` included as fallback).
- **Samples:** None required (synth engine only).
- **Documentation:** Includes PDF with notes and sweet spots for each patch, plus individual patch links for the browser editor.
- **Style:** Dark Techno, Rave, Ambient, Broken Beats; warm/wide pads and arps designed for club systems.
- **Author links:** [Soundcloud](https://soundcloud.com/deadriot_ncn), [Bandcamp](https://deadriot-ncn.bandcamp.com), [Spotify](https://open.spotify.com/artist/763Sp2pF8qoMUefsjC1MnA)

### GrainBlanc / GrainBlanc2

- **Wavetable:** Default (`wavetab.uf2` included).
- **Samples:** 8 samples (Tongue drum, synths, Koto, Pacifica) — upload all 8 `SAMPLE*.uf2` files.
- **Macro behavior:** **Knob A** and **Knob B** control variations or reverb (turn both knobs to explore each patch).
- **Style:** Ambient minimalist; GrainBlanc2 ("Daylight") focuses on light/shimmery textures. Shimmery leads, glassy pads, undulating soundscapes, bright arps.
- **Author links:** [Bandcamp](https://grainblanc.bandcamp.com/), [YouTube](https://www.youtube.com/@grainblanc_), [Instagram](https://www.instagram.com/grainblanc_/)

### Meska

- **Wavetable:** Default wavetable (no custom wavetable required).
- **Samples:** 8 samples — upload all 8 `SAMPLE*.uf2` files.
- **Macro behavior:**
  - **Knob A:** Master sensitivity. **Zero = no sound** (intentional). Start with Knob A up to hear sound.
  - **Knob B:** Varies per patch (some subtle, some obvious).
- **Style:** "Dark" side of Plinky; pitch drift, noise, exploits firmware bugs/glitches (may change with firmware updates).
- **Firmware:** Written on 0.A1, tested on 0.A2.
- **Performance feature:** Each preset includes a sequence — hit **Play** to hear sound example.
- **Author:** Meska (France). Contact: meskastatik@gmail.com, [YouTube](https://www.youtube.com/c/meska_statik)

### Meska2

- **Wavetable:** **Requires custom wavetable** — `wavetab.uf2` (10_VacuumTube_Meska from Plinky GitHub). **Pack will not sound correct without this wavetable.** Upload wavetable **after** presets and samples.
- **Samples:** 8 samples — upload all 8 `SAMPLE*.uf2` files.
- **Macro behavior:**
  - **Knob A:** Master sensitivity. **Zero = no sound** (intentional).
  - **Knob B:** Varies per patch. **12 o'clock = default value** (start here and wiggle to explore).
- **Style:** Emphasizes wavetable side; "dark" Plinky with pitch drift, noise, bugs/glitches.
- **Firmware:** Written on Plinky+ / Firmware 0.3B.
- **Performance feature:** Each preset includes a sequence — hit **Play** to hear sound example.
- **Author:** Meska (France). Contact: meskastatik@gmail.com, [YouTube](https://www.youtube.com/c/meska_statik)

---

## Patch links (Deadriot example)

**Deadriot** includes individual patch links for the browser-based patch editor. See `Plinky/Presets/Deadriot/2 Links.txt` for the full list. Example patches:

- **1 Arporino** (Arps): [link](https://plinkysynth.github.io/editor/?p=A9fErwIM92cBADeATpoLzQDNAgGAAgvOAM323FvDAKAAAwQCjGQFASEIARUbAcUCATQDA6oAZwQFwAH--wECAf8FAgIBBQQCAAEEAgoB-QIAAgABAgEBBQ0EAAIAAQEEAgQAAgICCAECBQECBQECBQECAgH.AgEDCQICAWEBIP8AhAMCAAReAQQMAWdTAUESAQRNAXJgAXBgAW9gAXJgAWlgAW5gAW8A)
- **2 7thSun** (Leads): [link](https://plinkysynth.github.io/editor/?p=AbMDAjymAwWpgLI0AwIBswIBgAIEgACKVgIBZQIBVQYBdAIBgAIBIQgBFQ8BZAUBEgUBTwYBqgYDwAD-AgMBAf0DDQEAAQEBBAIBAAIAAQQDCQEEAQEABAIAAQUCBAICCQEBBAIEAAICAggBAgUBAggBAQIDAgAEAwEEBQECAwICAWEBCG0BWGABAbQBAmABAmABN2ABdGABaGABUwUBH1oBdWABbsI_)
- **Full list:** 32 patches with categories (Arps, Leads, Bass, Pads, Weird, Sampler); see `2 Links.txt` in Deadriot folder.

For **other packs**, check for `2 Links.txt` or similar files in each pack folder.

---

## Related documentation

- **Plinky context:** `Cursor Docs/context/plinky-context.md`
- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md` (HW-018)
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md` (Plinky on USB MIDI ch 3)
- **Patch note template:** `Cursor Docs/templates/plinky-patch-note-template.md`
- **Sound design rules:** `Cursor Docs/context/rules/05-sound-design.md`

---

## Future enhancements

- [ ] Document **LPZW** and **wavetables** packs (currently listed in `plinky-context.md` but files not present in `Plinky/Presets/` folder; may be gitignored or stored elsewhere).
- [ ] Create **per-pack patch notes** using `plinky-patch-note-template.md` for quick sonic reference (sweet spots, macro behavior, per-preset descriptions).
- [ ] Add **wavetable swap workflow** to `Cursor Docs/workflows/` (how to swap wavetables without losing presets/samples).
- [ ] Track **firmware versions** per Plinky device in `hardware-inventory.md` (some packs are firmware-dependent).
- [ ] Optional: Create **`plinky-patch-links.md`** — centralized index of all browser editor links across all packs.

---

## Safety notes (from Plinky rules)

- **Never overwrite existing UF2 files** in the repo without an explicit backup plan.
- **Before uploading a new pack:** Back up the current Plinky drive contents to your computer.
- **Firmware-dependent packs:** Meska and Meska2 exploit firmware bugs/glitches; updating Plinky firmware may change the sound of these presets.
- **Wavetable dependency:** Some packs (e.g. Meska2) **require a specific wavetable** to sound correct. Always check the pack's dependency column before uploading.
- **Sample dependency:** Packs with sample dependencies (GrainBlanc, GrainBlanc2, Meska, Meska2) will not work correctly if samples are missing. Upload **all 8 `SAMPLE*.uf2` files** when required.

---

## Workflow for adding new packs

When a new preset pack is acquired:

1. **Add a row** to the **Preset packs** table above.
2. **Document dependencies:** Wavetable, samples, firmware version.
3. **Note macro behavior:** What do Knob A and Knob B do?
4. **Test installation:** Upload to Plinky and verify sound.
5. **Add pack folder** to `Plinky/Presets/<pack-name>/` (gitignore UF2 files per studio policy unless you want them tracked).
6. **Cross-reference:** Update `plinky-context.md` if the pack introduces new techniques or macro conventions.

---

*This inventory supports Librarian and Sound Design modes. Always RTFM per pack's readme before uploading.*
