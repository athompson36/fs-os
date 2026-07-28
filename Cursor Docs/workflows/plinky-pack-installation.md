# Plinky pack installation workflow — Flyover Studio OS

Step-by-step procedure for installing **Plinky preset packs** safely, with backup, dependency verification, and testing.

## Prerequisites

- **Plinky hardware** (HW-018) — Plinky or Plinky+
- **USB cable** — USB-A to B (or C, depending on your Plinky)
- **Computer** — macOS, Windows, or Linux with USB access
- **Preset pack** — Downloaded UF2 files (PRESETS.uf2, SAMPLE*.uf2, wavetab.uf2 as needed)
- **Pack index reference** — `Cursor Docs/inventories/plinky-pack-index.md` (check dependencies before installing)

---

## Safety: Always back up first

**Before uploading any pack, back up your current Plinky state.** You cannot undo a pack installation without a backup.

### Backup procedure

1. **Unplug all cables** from Plinky (Eurorack power, audio, gate/CV, MIDI).
2. **Connect USB only** — Use one USB port; do not power Plinky from Eurorack and USB simultaneously.
3. **Hold down the encoder** (rightmost knob) and **plug USB into your computer** (while holding encoder).
4. Plinky appears as a **USB drive** with a **"tunnel of lights" LED effect**.
5. **Copy the entire contents of the Plinky drive** to your computer:
   - Create a folder: `Plinky Backups/<date> - <current-pack-name>/` (e.g., `2026-07-28 - Factory Presets/`)
   - Drag all files from the Plinky drive to this backup folder.
   - Files to back up: `PRESETS.uf2`, `SAMPLE0.uf2` through `SAMPLE7.uf2` (if present), `wavetab.uf2`, `CURRENT.uf2`, any other `.uf2` files.
6. **Eject the Plinky drive** (optional, but recommended before uploading new files).
7. **Press the encoder** to reboot Plinky (or unplug USB).

**Important:** If you skip this backup step, you **cannot restore your previous presets** without re-downloading or re-uploading them.

---

## Pre-installation checklist

Before uploading a pack, verify dependencies and file integrity:

### 1. Check pack dependencies

Consult `Cursor Docs/inventories/plinky-pack-index.md` for the pack you're installing. Verify:

- [ ] **Wavetable dependency:** Does the pack require a custom `wavetab.uf2`? (e.g., Meska2 requires VacuumTube_Meska)
- [ ] **Sample dependency:** Does the pack include `SAMPLE0.uf2` through `SAMPLE7.uf2`? (e.g., GrainBlanc, Meska)
- [ ] **Firmware version:** Is your Plinky firmware compatible? (e.g., Meska written on 0.A1, tested on 0.A2; Meska2 for Plinky+ / 0.3B)

### 2. Gather all required files

Ensure you have **all files** for the pack in one folder on your computer:

- `PRESETS.uf2` — **Always required**
- `SAMPLE0.uf2` through `SAMPLE7.uf2` — **If the pack uses samples** (8 files; check pack index)
- `wavetab.uf2` — **If the pack requires a custom wavetable**
- Any **documentation** (PDF, TXT, links) — Review for pack-specific notes

### 3. Verify file sizes (optional but recommended)

- `PRESETS.uf2` should be **~2 MB** (varies slightly by pack; 32 presets + sequences).
- `SAMPLE*.uf2` files should be **~500 KB to 2 MB each** (varies by sample length).
- `wavetab.uf2` should be **~256 KB to 1 MB** (varies by wavetable count/size).

If any file is **unusually small** (e.g., < 10 KB), it may be corrupted — re-download before proceeding.

---

## Installation procedure

### Step 1: Enter USB bootloader mode

1. **Unplug all cables** from Plinky (Eurorack power, audio, gate/CV).
2. **Connect USB only** — One USB port; no Eurorack power.
3. **Hold down the encoder** (rightmost knob) and **plug USB into your computer** (while holding).
4. Plinky appears as a **USB drive** with **"tunnel of lights" LED effect**.

**Note:** If the tunnel of lights doesn't appear, Plinky may not have entered bootloader mode. Unplug USB, try again, and hold the encoder **before** plugging in USB.

### Step 2: Upload files (one at a time)

**Important:** Upload files **one at a time**. Wait for the "tunnel of lights" to reappear after each file before dragging the next file.

#### Upload order

1. **`PRESETS.uf2`** — Drag to Plinky drive. LEDs will **flicker** (this is normal). Wait for **tunnel of lights** to return.
2. **`SAMPLE0.uf2`** — Drag to Plinky drive (if pack uses samples). Wait for tunnel of lights.
3. **`SAMPLE1.uf2`** — Repeat for SAMPLE1 through SAMPLE7 (8 files total if pack uses samples).
4. **`wavetab.uf2`** — Drag to Plinky drive (if pack requires custom wavetable). Wait for tunnel of lights.

**Do not:**
- Drag multiple files at once (may cause upload failure or incomplete flashing).
- Rename files (Plinky expects exact filenames: `PRESETS.uf2`, `SAMPLE0.uf2`, etc.).
- Interrupt uploads (LED flickering means flashing in progress; wait for tunnel of lights).

### Step 3: Reboot Plinky

1. After **all files** are uploaded, the **tunnel of lights** will appear one final time.
2. **Press the encoder** to reset and reboot Plinky.
3. Plinky will boot into the new preset pack.

**Note:** If Plinky doesn't reboot, unplug USB and reconnect (without holding encoder) to exit bootloader mode.

---

## Post-installation testing

After installation, verify the pack loaded correctly:

### 1. Test presets

- **Turn Knob A up** — Many packs (e.g., Meska, Meska2) use Knob A as "master sensitivity"; zero = no sound.
- **Press the encoder** (Play button) — Most packs include sequences per preset; hit Play to hear sound examples.
- **Cycle through presets** — Navigate with encoder to test multiple presets.
- **Check Knob B behavior** — Each pack documents Knob B assignments; try wiggling Knob B to verify response.

### 2. Verify samples (if applicable)

If the pack uses samples (e.g., GrainBlanc, Meska):

- Test a preset that uses samples (check pack documentation or `2 Links.txt` for sample-based presets).
- If you hear **no sound** or **glitches**, re-upload all `SAMPLE*.uf2` files (one file may have failed to upload).

### 3. Verify wavetable (if applicable)

If the pack requires a custom wavetable (e.g., Meska2 with VacuumTube_Meska):

- Test a preset that uses the wavetable.
- If the sound is **wrong** or **harsh**, re-upload `wavetab.uf2` (wavetable may not have loaded correctly).

---

## Troubleshooting

### Plinky won't enter bootloader mode (no tunnel of lights)

- **Solution:** Hold the encoder **before** plugging USB (not after). Try unplugging and re-plugging while holding.
- **Check USB cable:** Some USB cables are charge-only (no data); use a USB cable that supports data transfer.

### LEDs flicker forever (upload stuck)

- **Solution:** Unplug USB, wait 10 seconds, re-enter bootloader mode, and try uploading the file again.
- **Check file integrity:** Re-download the UF2 file; it may be corrupted.

### Presets sound wrong after installation

- **Wavetable issue:** Did the pack require a custom `wavetab.uf2`? Re-upload wavetable.
- **Sample issue:** Did the pack include `SAMPLE*.uf2` files? Re-upload all 8 samples (or verify which samples the pack uses).
- **Firmware issue:** Some packs (e.g., Meska, Meska2) are firmware-dependent. Check pack notes in `plinky-pack-index.md`; you may need to update (or downgrade) Plinky firmware.

### No sound from presets

- **Knob A at zero:** Many packs use Knob A as "master sensitivity." Turn Knob A up to hear sound.
- **Audio output not patched:** Check audio cable from Plinky to your interface/mixer.
- **MIDI channel mismatch:** If using Plinky as a MIDI synth, verify MIDI channel (default: ch 3 per studio layout) and ensure MIDI notes are being sent.

### Want to restore previous presets

- **Solution:** Re-enter bootloader mode and re-upload your backup files (`PRESETS.uf2`, `SAMPLE*.uf2`, `wavetab.uf2` from your backup folder).
- **Important:** This is why you **always back up first** — restoring is as simple as re-uploading your backup UF2 files.

---

## Pack-specific notes

### Deadriot

- **No samples** — Skip SAMPLE*.uf2 uploads.
- **Default wavetable** — Upload included `wavetab.uf2` (factory wavetable; optional if you already have it).
- **Documentation** — Includes PDF with per-patch sweet spots and notes.

### GrainBlanc / GrainBlanc2

- **8 samples required** — Upload `SAMPLE0.uf2` through `SAMPLE7.uf2` (Tongue drum, synths, Koto, Pacifica).
- **Default wavetable** — Upload included `wavetab.uf2` (factory wavetable; optional).
- **Macro behavior** — Knob A and Knob B control variations or reverb; turn both knobs to explore.

### Meska

- **8 samples required** — Upload all 8 `SAMPLE*.uf2` files.
- **Default wavetable** — No custom wavetable needed (uses factory wavetable).
- **Knob A = master sensitivity** — **Zero = no sound**. Start with Knob A up.
- **Firmware-dependent** — Written on 0.A1, tested on 0.A2. Exploits firmware glitches; may sound different on newer firmware.

### Meska2

- **Custom wavetable REQUIRED** — Upload `wavetab.uf2` (VacuumTube_Meska) **after** PRESETS and SAMPLES. Pack will not sound correct without this wavetable.
- **8 samples required** — Upload all 8 `SAMPLE*.uf2` files.
- **Knob A = master sensitivity** — **Zero = no sound**.
- **Knob B default = 12 o'clock** — Start at 12 o'clock and wiggle to explore.
- **Firmware-dependent** — Written on Plinky+ / Firmware 0.3B.

---

## Related documentation

- **Pack index (dependencies, macro behavior):** `Cursor Docs/inventories/plinky-pack-index.md`
- **Plinky context:** `Cursor Docs/context/plinky-context.md`
- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md` (HW-018)
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md` (Plinky on USB MIDI ch 3)
- **Patch note template:** `Cursor Docs/templates/plinky-patch-note-template.md`
- **Official installation guide:** [Plinky.com/presets](https://plinkysynth.com/presets)
- **Browser patch editor:** [plinkysynth.github.io/editor/](https://plinkysynth.github.io/editor/)

---

## Quick reference card

| Step | Action | Wait for tunnel of lights? |
|------|--------|----------------------------|
| 0 | **Backup** current Plinky state | N/A |
| 1 | Hold encoder + plug USB (bootloader mode) | Yes (initial) |
| 2 | Upload `PRESETS.uf2` | Yes |
| 3 | Upload `SAMPLE0.uf2` (if pack uses samples) | Yes |
| 4 | Upload `SAMPLE1.uf2` through `SAMPLE7.uf2` (one at a time) | Yes (after each) |
| 5 | Upload `wavetab.uf2` (if pack requires custom wavetable) | Yes |
| 6 | Press encoder to reboot | N/A |
| 7 | Test presets (turn Knob A up; hit Play) | N/A |

---

*This workflow supports Sound Design mode. Always back up before installing packs. Treat UF2 files as immutable source media per studio policy.*
