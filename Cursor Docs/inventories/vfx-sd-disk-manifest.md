# VFX-SD disk manifest — Flyover Studio OS

Master inventory of **Ensoniq VFX-SD backup media** (HFE disk images, IMG files, Gotek configurations). Tracks disk categories, patch counts, and archival status.

## Important: Immutable media policy

- **All HFE, IMG, CFG, and ZIP files are immutable source media.** Never modify, rename, or move originals without explicit owner approval and a documented backup plan.
- **Text manifests are the source of truth** for organization. Binary assets are referenced, never rewritten.
- **Before any conversion or experiment:** Create a mirrored `working/` folder; leave originals untouched.
- See `Cursor Docs/context/rules/07-ensoniq-archival-media.md` for full policy.

---

## Quick reference

- **Total HFE disk images:** TBD (update after scan)
- **Total IMG system/library images:** TBD
- **Total Gotek CFG files:** TBD
- **Last audit date:** 2026-07-28 (manifest template created; Ensoniq folder not yet scanned)
- **Device:** Ensoniq VFX-SD (hardware ID: HW-017)
- **Physical location:** TBD (see `hardware-inventory.md`)
- **Backup media location (on disk):** `Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/` (gitignored; binary assets)

---

## VFX-SD backup media structure (expected)

Based on `ensoniq-context.md`, the Ensoniq folder is expected to contain:

```
Ensoniq/
  ensoniq-vfx-sd/
    VFX-SD Backup/
      ATW/              — ~133 HFE disk images
      Ensoniq/          — ~20 HFE disk images
      Blanks/           — ~240 HFE blank disk images
      VFX_SD_OS.img     — VFX-SD operating system image (OS)
      VFX_SD_Library.img — Stock factory library image
      *.cfg             — Gotek configuration files (HXCSDFE.CFG, etc.)
    VFX-SD_Service_Manual.pdf
    VFX-SD_Owner_Manual.pdf
    VFX-SD_MIDI_Implementation.pdf
    VFX_SD_Library_Inventory.xlsx — spreadsheet with patch/library data
    Gotek_Documentation/ — Gotek model PDFs, USB formatting notes
```

**Note:** This structure is based on documentation; actual folder scan TBD once Ensoniq folder is available in the workspace.

---

## Disk inventory

### ATW folder (~133 HFE disks)

| Disk ID | Filename | Category | Patch count | Author / source | Notes | Status |
|---------|----------|----------|-------------|-----------------|-------|--------|
| ATW-001 | TBD | TBD | TBD | TBD | TBD | Archived |
| ATW-002 | TBD | TBD | TBD | TBD | TBD | Archived |
| ... | (expand after folder scan) | | | | | |

**Instructions for completion:**

1. Run `ls -1 Ensoniq/ensoniq-vfx-sd/VFX-SD\ Backup/ATW/ | sort` to list all HFE files.
2. For each file, add a row with: disk ID, filename, category (if known from filename or library workbook), patch count (from workbook or manual inspection), author/source, notes.
3. Use `TBD` for unknown fields; **never guess** at disk contents.

### Ensoniq folder (~20 HFE disks)

| Disk ID | Filename | Category | Patch count | Author / source | Notes | Status |
|---------|----------|----------|-------------|-----------------|-------|--------|
| ENS-001 | TBD | TBD | TBD | TBD | TBD | Archived |
| ENS-002 | TBD | TBD | TBD | TBD | TBD | Archived |
| ... | (expand after folder scan) | | | | | |

**Instructions for completion:** Same as ATW folder above.

### Blanks folder (~240 HFE blank disks)

| Disk ID | Filename | Notes | Status |
|---------|----------|-------|--------|
| BLANK-001 | TBD | Empty/formatted disk | Archived |
| BLANK-002 | TBD | Empty/formatted disk | Archived |
| ... | (expand after folder scan) | | |

**Note:** Blank disks are typically pre-formatted HFE images for Gotek use. No patch inventory needed; track count and file size only.

---

## System and library images

| Image ID | Filename | Type | Size | Purpose | Notes | Status |
|----------|----------|------|------|---------|-------|--------|
| SYS-001 | `VFX_SD_OS.img` | Operating system | TBD | VFX-SD OS boot image for Gotek | **Immutable** — never modify; create working copy for experiments | Archived |
| LIB-001 | `VFX_SD_Library.img` | Factory library | TBD | Stock VFX-SD factory sound library | **Immutable** — reference for reset/restore | Archived |

---

## Gotek configuration files

| Config ID | Filename | Type | Purpose | Notes | Status |
|-----------|----------|------|---------|-------|--------|
| CFG-001 | `HXCSDFE.CFG` | Gotek config | HxC floppy emulator settings for VFX-SD | **Immutable** — backup before changes | Archived |
| CFG-002 | TBD | TBD | TBD | TBD | Archived |

**Instructions for completion:** List all `.cfg` files in the backup folder; note purpose and Gotek model compatibility.

---

## Documentation and reference files

| Doc ID | Filename | Type | Purpose | Location | Notes |
|--------|----------|------|---------|----------|-------|
| DOC-001 | `VFX-SD_Service_Manual.pdf` | PDF manual | Service and repair reference | `Ensoniq/ensoniq-vfx-sd/` | **Immutable** — gitignored; reference only |
| DOC-002 | `VFX-SD_Owner_Manual.pdf` | PDF manual | User operation reference | `Ensoniq/ensoniq-vfx-sd/` | **Immutable** |
| DOC-003 | `VFX-SD_MIDI_Implementation.pdf` | PDF spec | MIDI CC, SysEx, channel implementation | `Ensoniq/ensoniq-vfx-sd/` | **Immutable**; see also `manuals-reference.md` |
| DOC-004 | `VFX_SD_Library_Inventory.xlsx` | Spreadsheet | Patch/bank inventory, categories, authors | `Ensoniq/ensoniq-vfx-sd/` | **Working document** — may be edited to track patches; prefer markdown manifest for version control |
| DOC-005 | Gotek documentation | PDF folder | Gotek model PDFs, USB formatting notes | `Ensoniq/ensoniq-vfx-sd/Gotek_Documentation/` | Reference for Gotek hardware setup |

---

## Patch library summary (from VFX_SD_Library_Inventory.xlsx)

**Placeholder:** This section will summarize the VFX-SD patch library once the spreadsheet is scanned. Include:

- Total banks
- Total patches
- Patch categories (synth, bass, pad, lead, FX, etc.)
- Notable patches or signature sounds
- Multi-patches (layered programs)

**Instructions for completion:** Read `VFX_SD_Library_Inventory.xlsx` and generate a markdown summary table here. Use rows like:

| Bank | Patch range | Category | Author / source | Notes |
|------|-------------|----------|-----------------|-------|
| TBD | TBD | TBD | TBD | TBD |

---

## Workflow: Working with VFX-SD backup media

### Reading disks

1. **Never modify** HFE/IMG files in the `VFX-SD Backup/` folder.
2. Use **Gotek emulator** with HxC firmware to mount HFE files on the VFX-SD floppy drive.
3. Navigate disks on VFX-SD using front-panel controls; audition patches; capture MIDI data via Roland UM-1 (USB MIDI adapter).

### Creating a working copy

If you need to convert, rename, or experiment with disks:

1. **Create a mirrored folder:** `Ensoniq/ensoniq-vfx-sd/VFX-SD Backup Working/`
2. **Copy HFE files** to the working folder.
3. **Document changes** in this manifest (add a "Working copy" column or separate table).
4. **Never overwrite originals** in the main backup folder.

### SysEx and patch backup

- Use **MIDI SysEx librarian** (e.g. SysEx Librarian on macOS, MIDI-OX on Windows) via Roland UM-1 to dump patches from VFX-SD to computer.
- Save SysEx files in a separate folder: `Ensoniq/ensoniq-vfx-sd/SysEx Backups/` (create if needed).
- Document SysEx files in a new inventory: `Cursor Docs/inventories/vfx-sd-sysex-manifest.md` (future enhancement).

---

## Gotek setup notes

**Placeholder:** Document Gotek model, firmware version, USB drive format, and HFE file naming conventions once Gotek documentation is scanned.

### Expected Gotek workflow (from ensoniq-context.md)

1. **Gotek model:** TBD (check Gotek Documentation folder for model PDFs).
2. **Firmware:** HxC (HXCSDFE).
3. **USB drive format:** FAT32 (verify in Gotek docs).
4. **HFE file naming:** TBD (some Gotek firmware requires specific naming or folder structure).
5. **Configuration file:** `HXCSDFE.CFG` — controls display, button behavior, disk selection.

---

## Related documentation

- **Ensoniq context:** `Cursor Docs/context/ensoniq-context.md`
- **Ensoniq rules:** `Cursor Docs/context/rules/07-ensoniq-archival-media.md`
- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md` (HW-017: Ensoniq VFX-SD)
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md` (VFX-SD via Roland UM-1, ch 9)
- **Manuals reference:** `Cursor Docs/inventories/manuals-reference.md` (VFX-SD manuals + MIDI implementation)
- **Asset manifest workflow:** `Cursor Docs/workflows/asset-manifest-workflow.md`

---

## Future enhancements

- [ ] Scan Ensoniq folder and populate disk inventory tables (ATW, Ensoniq, Blanks).
- [ ] Summarize `VFX_SD_Library_Inventory.xlsx` in markdown (patch categories, bank structure).
- [ ] Document Gotek model, firmware version, and USB workflow (from Gotek Documentation folder).
- [ ] Create `mirage-disk-manifest.md` for Mirage HFE backups (separate device).
- [ ] Create `vfx-sd-sysex-manifest.md` for MIDI SysEx patch dumps (if created).
- [ ] Optional: Generate **per-bank patch notes** (patch name, category, sonic description, MIDI CC sweet spots) using a template (see `Cursor Docs/templates/ensoniq-patch-capture-template.md` — TBD).
- [ ] Document **working-copy policy** in `Cursor Docs/workflows/ensoniq-working-copy-policy.md`.
- [ ] Add **Gotek workflow** to `Cursor Docs/workflows/gotek-workflow.md`.

---

## Safety checklist

- [ ] **Never modify original HFE/IMG files** — always work from a mirrored `working/` folder.
- [ ] **Backup before Gotek firmware updates** — flash new firmware only after confirming HFE compatibility.
- [ ] **Test USB drive compatibility** — some Gotek models require specific FAT32 cluster sizes or USB 2.0 drives.
- [ ] **Verify MIDI channel** — VFX-SD primary channel is **9** per studio MIDI layout; set on device and in DAW.
- [ ] **SysEx backup frequency** — dump patches to SysEx files after creating new sounds or editing factory patches.

---

*This manifest supports Librarian and Studio Tech modes. Treat all binary media as immutable unless explicitly authorized to create working copies.*
