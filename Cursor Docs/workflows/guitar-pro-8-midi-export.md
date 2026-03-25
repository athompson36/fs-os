# Workflow: Guitar Pro 8 → MIDI (all instruments, GM drums)

## Objective
Produce **Standard MIDI Files (`.mid`)** from Guitar Pro 8 scores so **guitar, bass, keys, and drums** can be imported into a DAW, **Zynthian**, or other GM-aware targets.

## Preconditions
- Score authored in **Guitar Pro 8** with **one instrument per track** where possible (cleaner MIDI tracks).
- Drum track uses **GM-style** percussion mapping (correct note numbers for kick, snare, hi-hat, etc.).
- Software inventory: **SW-001** in `Cursor Docs/inventories/software-inventory.md`.

## Steps (Guitar Pro 8)

1. **Open** the `.gp` / project file and verify tempo, time signature, and track list.
2. **Drums only:** Confirm the drum instrument is set up as **percussion** with **GM** mapping (adjust in track/instrument settings if a kit sounds wrong after export).
3. **Export full score**
   - Use **File → Export → MIDI** (wording may be **Export** / **MIDI** depending on localization).
   - Save as e.g. `SongTitle_full_v01.mid`.
   - Result is usually **Type 1 MIDI** with **multiple tracks** aligned to GP tracks.
4. **Export a single instrument** (optional)
   - **Mute** all tracks except the target instrument **or** **solo** the target track, then export MIDI again — OR export the full file and isolate the track in your DAW.
   - Name clearly: `SongTitle_drums_v01.mid`, `SongTitle_bass_v01.mid`, etc.
5. **Verify import**
   - Import into Studio One (or target DAW): check **track separation**, **program change** messages if unwanted, and **drum channel** (route to GM drum instrument; often ch **10**).
   - For **Zynthian**: import or load MIDI per chain; align **MIDI channel** with the chain’s channel (may differ from GP’s internal channel — adjust in Zynthian MIDI settings).

## GM drum reminder
- **Pitches** on the drum track = **GM percussion map** (not melodic notes).
- If playback is wrong, first fix **note numbers** in GP, then re-export.

## Validation checklist
- [ ] All intended instruments appear as separate MIDI tracks (or deliberate merge).
- [ ] Drums trigger correct kit pieces in a GM drum plugin or module.
- [ ] Tempo and length match the GP score.
- [ ] File saved beside project with version in filename.

## Rollback
- Keep the **Guitar Pro source file**; MIDI is always regenerable from it.
