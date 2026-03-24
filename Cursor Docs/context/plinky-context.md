# Plinky Context

## What is present
- Root preset file: `Plinky/Presets/PRESETS.uf2`
- Preset packs: Deadriot, GrainBlanc, GrainBlanc2, LPZW, Meska, Meska2, wavetables
- Wavetable folders: Wavetable_01_Original_Miunau, Wavetable_02_Additive_Harmonics, Wavetable_03_FM_Harmonics, Wavetable_04_FM_Overtones, Wavetable_05_FM_Complex, Wavetable_06_Additive_Drawbar, Wavetable_07_Additive_Complex, Wavetable_08_Phase_Vowels, Wavetable_09_Wavefolder_Meska, Wavetable_10_VacuumTube_Meska, Wavetable_11_Spectral_Triangle_Meska

## Important observations from included notes
- Some packs require a specific wavetable file (`wavetab.uf2`) to sound correct.
- Some packs require sample UF2 files in addition to the preset file.
- Presets often expose **Knob A** and **Knob B** as macro controls.
- Patch-editor URLs exist in included txt files and should be preserved in manifests.

## Cursor behavior for Plinky tasks
- Never overwrite existing UF2 files in place without first creating a backup path in the plan.
- When organizing preset packs, create a text manifest that includes:
  - pack name
  - author
  - wavetable dependency
  - sample dependency
  - installation steps
  - notable macro behavior
  - links to browser editor patches
- If asked to design sounds, return both:
  - a sonic concept description
  - a practical macro/performance note set

## Recommended future docs
- `docs/inventories/plinky-pack-index.md`
- `docs/inventories/plinky-patch-links.md`
- `docs/workflows/plinky-pack-installation.md`
- `docs/templates/plinky-patch-note-template.md`
