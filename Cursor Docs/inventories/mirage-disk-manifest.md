# Mirage disk manifest — Flyover Studio OS

Master inventory of **Ensoniq Mirage** backup media (HFE disk images, HXCSDFE configuration files, USB backup archives). Tracks disk categories, sample libraries, and archival status.

## Important: Immutable media policy

**All HFE, CFG, and ZIP files in `Ensoniq/ensoniq-mirage/mirage-backup/` are immutable source media.**

- **Never modify originals** — Always work from a mirrored `working/` folder if you need to convert, rename, or experiment.
- **Before loading a disk:** Verify the HFE file is uncorrupted (check file size; typical HFE = ~880 KB for Ensoniq 3.5" DD disk).
- **After creating or editing samples:** Back up via floppy dump or MIDI SysEx (if applicable) to preserve changes.

See `Cursor Docs/context/rules/07-ensoniq-archival-media.md` for full policy.

---

## Quick reference

- **Total HFE disk images:** TBD (update after scan)
- **Total CFG configuration files:** TBD
- **Total backup ZIP archives:** TBD
- **Last audit date:** 2026-07-28 (manifest template created; Mirage folder not yet scanned)
- **Device:** Ensoniq Mirage (sampler / synth workstation)
- **Physical location:** TBD (see `hardware-inventory.md` if Mirage is tracked)
- **Backup media location (on disk):** `Ensoniq/ensoniq-mirage/mirage-backup/` (gitignored; binary assets)

---

## Mirage backup media structure (expected)

Based on `ensoniq-context.md`, the Mirage folder is expected to contain:

```
Ensoniq/
  ensoniq-mirage/
    mirage-backup/
      *.hfe                — HFE disk images (sample libraries, presets)
      HXCSDFE.CFG          — Gotek configuration file(s) for Mirage
      *.zip                — USB backup archive(s)
    Mirage_Manual.pdf      — User manual (if present)
    Mirage_MIDI_Implementation.pdf — MIDI spec (if present)
```

**Note:** This structure is based on documentation; actual folder scan TBD once Mirage folder is available in the workspace.

---

## Disk inventory

### HFE disk images

| Disk ID | Filename | Category | Sample library / content | Author / source | Notes | Status |
|---------|----------|----------|--------------------------|-----------------|-------|--------|
| MIR-001 | TBD | TBD | TBD | TBD | TBD | Archived |
| MIR-002 | TBD | TBD | TBD | TBD | TBD | Archived |
| ... | (expand after folder scan) | | | | | |

**Instructions for completion:**

1. Run `ls -1 Ensoniq/ensoniq-mirage/mirage-backup/*.hfe | sort` to list all HFE files.
2. For each file, add a row with: disk ID, filename, category (factory, custom library, blanks, etc.), sample library name or content description, author/source, notes.
3. Use `TBD` for unknown fields; **never guess** at disk contents.

**Common Mirage disk categories:**
- **Factory samples** — Original Ensoniq sample libraries
- **Third-party libraries** — Commercial or user-created sample packs
- **Custom samples** — User-recorded or edited samples
- **Blank disks** — Pre-formatted HFE images for Gotek use

---

## Gotek configuration files

| Config ID | Filename | Type | Purpose | Notes | Status |
|-----------|----------|------|---------|-------|--------|
| CFG-MIR-001 | `HXCSDFE.CFG` | Gotek config | HxC floppy emulator settings for Mirage | **Immutable** — backup before changes | Archived |
| CFG-MIR-002 | TBD | TBD | TBD | TBD | Archived |

**Instructions for completion:** List all `.cfg` files in the backup folder; note purpose and Gotek model compatibility (Mirage may use different Gotek settings than VFX-SD).

---

## Backup archives (ZIP)

| Archive ID | Filename | Type | Contents | Backup date | Notes | Status |
|------------|----------|------|----------|-------------|-------|--------|
| ZIP-MIR-001 | TBD | USB backup ZIP | TBD (HFE disks, CFG files, etc.) | TBD | **Immutable** — extract to working folder, do not modify ZIP | Archived |
| ZIP-MIR-002 | TBD | TBD | TBD | TBD | TBD | Archived |

**Instructions for completion:** List all `.zip` files in the backup folder; note contents, backup date (from filename or metadata), and purpose.

---

## Sample library summary (from HFE disks)

**Placeholder:** This section will summarize the Mirage sample library once disks are scanned. Include:

- Total sample disks
- Sample categories (acoustic instruments, drums, synth textures, vocal samples, FX, etc.)
- Notable sample libraries (factory, third-party, custom)
- Sample format notes (Mirage uses 8-bit samples at variable sample rates; note any specifics)

**Instructions for completion:** After loading HFE disks via Gotek, audition samples on Mirage and document library names, sample counts, and sonic character. Use rows like:

| Disk name | Sample count | Category | Sonic character | Author / source | Notes |
|-----------|--------------|----------|-----------------|-----------------|-------|
| TBD | TBD | TBD | TBD | TBD | TBD |

---

## Workflow: Working with Mirage backup media

### Reading disks

1. **Never modify** HFE files in the `mirage-backup/` folder.
2. Use **Gotek emulator** with HxC firmware to mount HFE files on the Mirage floppy drive.
3. Navigate disks on Mirage using front-panel controls; audition samples; load samples into memory.

**Note:** Mirage-specific Gotek setup may differ from VFX-SD. Check `HXCSDFE.CFG` settings and Gotek documentation for Mirage compatibility.

### Creating a working copy

If you need to convert, rename, or experiment with disks:

1. **Create a mirrored folder:** `Ensoniq/ensoniq-mirage/mirage-backup-working/`
2. **Copy HFE files** to the working folder.
3. **Document changes** in this manifest (add a "Working copy" column or separate table).
4. **Never overwrite originals** in the main backup folder.

### Sample backup (if creating custom samples)

- **Mirage does not use MIDI SysEx** for sample dumps (unlike VFX-SD patches). Samples are stored on floppy disks.
- To back up custom samples:
  1. Save samples to a floppy disk on Mirage (or Gotek-emulated disk).
  2. Copy the resulting HFE file from Gotek USB drive to `mirage-backup/` (or `mirage-backup-working/` if experimental).
  3. Document the disk in this manifest.

---

## Gotek setup notes (Mirage-specific)

**Placeholder:** Document Gotek model, firmware version, USB drive format, and HFE file naming conventions once Gotek documentation for Mirage is reviewed.

### Expected Gotek workflow (from ensoniq-context.md)

1. **Gotek model:** TBD (check if same Gotek as VFX-SD, or separate unit)
2. **Firmware:** HxC (HXCSDFE)
3. **USB drive format:** FAT32 (< 32GB capacity)
4. **HFE file naming:** TBD (some Gotek firmware requires specific naming or folder structure)
5. **Configuration file:** `HXCSDFE.CFG` — controls display, button behavior, disk selection

**Mirage-specific notes:**
- Mirage floppy interface may have different timing or formatting requirements than VFX-SD. Verify Gotek compatibility with Mirage-specific HFE images.
- Mirage uses **8-bit samples** at **variable sample rates** (typically 10–33 kHz). HFE disks contain both sample data and instrument definitions.

---

## Related documentation

- **Ensoniq context:** `Cursor Docs/context/ensoniq-context.md`
- **Ensoniq rules:** `Cursor Docs/context/rules/07-ensoniq-archival-media.md`
- **VFX-SD disk manifest:** `Cursor Docs/inventories/vfx-sd-disk-manifest.md` (similar structure; Gotek workflow applies to both)
- **Gotek workflow:** `Cursor Docs/workflows/gotek-workflow.md` (VFX-SD-focused, but general principles apply to Mirage)
- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md` (if Mirage is tracked; otherwise note in "Devices not tracked" section)
- **Manuals reference:** `Cursor Docs/inventories/manuals-reference.md` (if Mirage manuals are tracked)

---

## Future enhancements

- [ ] Scan Mirage backup folder and populate disk inventory tables.
- [ ] Summarize sample libraries in markdown (sample categories, disk structure).
- [ ] Document Gotek setup for Mirage (if different from VFX-SD setup).
- [ ] Create **per-disk sample notes** (disk name, sample names, sonic character) using a template (optional).
- [ ] Document **Mirage-specific workflows** — e.g., sampling procedure, loop points, pitch/filter settings (if Mirage is actively used).
- [ ] Add **Mirage hardware entry** to `hardware-inventory.md` (if device is present in studio).

---

## Safety checklist

- [ ] **Never modify original HFE files** — always work from a mirrored `working/` folder.
- [ ] **Backup before Gotek firmware updates** — flash new firmware only after confirming Mirage HFE compatibility.
- [ ] **Test USB drive compatibility** — some Gotek models require specific FAT32 cluster sizes or USB 2.0 drives.
- [ ] **Verify disk format** — Mirage disks are Ensoniq-specific format; verify HFE compatibility with Mirage before loading.
- [ ] **Sample backup frequency** — After creating custom samples, immediately save to disk and copy HFE to backup folder.

---

## Notes on Mirage vs VFX-SD

**Key differences:**

| Feature | Mirage | VFX-SD |
|---------|--------|--------|
| **Primary function** | 8-bit sampler | Synth workstation (synthesis + sampling) |
| **Sample format** | 8-bit, 10–33 kHz variable rate | 16-bit (if sampling option installed) |
| **Disk format** | Ensoniq-specific floppy format | Ensoniq-specific floppy format (different from Mirage) |
| **MIDI SysEx** | Limited (no sample dumps via SysEx) | Full SysEx support (patches, banks, sequences) |
| **Gotek compatibility** | Yes (HFE images via HxC firmware) | Yes (HFE images via HxC firmware) |
| **Backup workflow** | Floppy dumps (HFE files) | Floppy dumps (HFE) + MIDI SysEx |

**Important:** Mirage HFE disks are **not compatible** with VFX-SD, and vice versa. Each device requires its own set of HFE images.

---

*This manifest supports Librarian and Studio Tech modes. Treat all binary media as immutable unless explicitly authorized to create working copies.*
