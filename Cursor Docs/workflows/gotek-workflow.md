# Gotek workflow — Ensoniq VFX-SD — Flyover Studio OS

Step-by-step procedure for using a **Gotek floppy emulator** with the **Ensoniq VFX-SD** to load HFE disk images, navigate patches, and back up sounds via MIDI SysEx.

## Prerequisites

- **Ensoniq VFX-SD** (HW-017) — 61-key synth workstation with 3.5" floppy drive
- **Gotek floppy emulator** — HxC firmware recommended (FlashFloppy also works)
- **USB drive** — FAT32 formatted; 2GB to 32GB recommended
- **HFE disk images** — Ensoniq VFX-SD compatible disk images (see `Cursor Docs/inventories/vfx-sd-disk-manifest.md`)
- **Roland UM-1** (HW-014) — USB-to-DIN MIDI adapter (for SysEx backup)
- **Computer** — For managing HFE files, USB drive formatting, and MIDI SysEx operations

---

## Safety: Immutable media policy

**All HFE, IMG, and CFG files in `Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/` are immutable source media.**

- **Never modify originals** — Always work from a mirrored `working/` folder if you need to convert, rename, or experiment.
- **Before loading a disk:** Verify the HFE file is uncorrupted (check file size; typical HFE = ~880 KB for Ensoniq 3.5" DD disk).
- **After editing patches on VFX-SD:** Back up via MIDI SysEx to preserve changes (HFE files on USB are read-only once loaded).

See `Cursor Docs/context/rules/07-ensoniq-archival-media.md` for full policy.

---

## Gotek setup (one-time)

### 1. Install Gotek hardware

1. **Power off VFX-SD** — Unplug AC power.
2. **Remove original floppy drive** (if present) — Unscrew drive from VFX-SD floppy bay; disconnect ribbon cable and power connector.
3. **Install Gotek** — Mount Gotek in floppy bay; connect ribbon cable (pin 1 to pin 1; check for twist in cable if needed); connect power (standard floppy power connector).
4. **Verify jumper settings** — Consult Gotek/HxC documentation for correct jumpers (typically: S0/S1 for drive select;MotorA/MotorB for motor signal).

### 2. Flash Gotek firmware (if not already HxC/FlashFloppy)

- **HxC firmware:** Download from [hxc2001.com](https://hxc2001.com) → Flash to Gotek via USB bootloader.
- **FlashFloppy firmware:** Download from [github.com/keirf/flashfloppy](https://github.com/keirf/flashfloppy) → Flash to Gotek via USB bootloader.

**Recommended:** HxC firmware (HXCSDFE) — includes on-screen disk selector and configuration file support.

### 3. Format USB drive

- **File system:** FAT32
- **Allocation unit size:** 4096 bytes (4 KB) or default
- **Volume label:** `ENSONIQ` (optional, but helpful)
- **Capacity:** 2GB to 32GB (Gotek may not support > 32GB; check firmware docs)

**Windows:** Right-click USB drive → Format → FAT32 → Start  
**macOS:** Disk Utility → Erase → MS-DOS (FAT) → Erase  
**Linux:** `sudo mkfs.vfat -F 32 /dev/sdX1` (replace `sdX1` with your USB drive partition)

### 4. Copy HFE files to USB drive

- **Copy** (do not move) HFE files from `Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/` to USB drive root or subfolders.
- **Folder structure:** Gotek firmware supports folders; organize by category (e.g., `ATW/`, `Ensoniq/`, `Blanks/`).
- **File naming:** HxC supports long filenames; FlashFloppy may require 8.3 naming (check firmware docs).

**Example USB structure:**

```
USB:/
  ATW/
    disk001.hfe
    disk002.hfe
    ...
  Ensoniq/
    factory01.hfe
    factory02.hfe
    ...
  Blanks/
    blank01.hfe
    ...
  HXCSDFE.CFG  (Gotek config file; copy from backup folder)
```

### 5. Configure Gotek (HxC firmware)

If using HxC firmware with LCD screen:

1. **Insert USB drive** into Gotek.
2. **Power on VFX-SD** — Gotek will boot and display disk list.
3. **Press Gotek buttons** to navigate disk list (up/down to select disk; SELECT button to load).
4. **Edit `HXCSDFE.CFG`** (optional) — Copy config file from `Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/` to USB root; adjust settings (display contrast, button behavior, autoboot disk).

---

## Loading a disk image

### Step 1: Insert USB drive and select disk

1. **Power off VFX-SD** (optional, but safer).
2. **Insert USB drive** into Gotek.
3. **Power on VFX-SD** — Gotek displays disk list.
4. **Navigate to desired disk** — Use Gotek buttons (up/down arrows) to scroll through HFE files.
5. **Press SELECT** (or equivalent button) to load disk — Gotek LED will light (indicating disk is "mounted").

**Note:** If Gotek does not display disk list, check:
- USB drive is FAT32 and < 32GB.
- HFE files are in root or subfolder (check firmware folder support).
- Gotek firmware is installed correctly.

### Step 2: Access disk on VFX-SD

1. **On VFX-SD:** Press **DISK** button (or equivalent; check VFX-SD manual for disk menu).
2. **VFX-SD displays disk contents** — Banks, patches, sequences, etc.
3. **Navigate and load patches** — Use VFX-SD front-panel controls to browse and load sounds.

**Disk operations on VFX-SD:**
- **Load sound/bank:** Select item from disk menu; press LOAD/ENTER.
- **Save sound/bank:** Create or edit sound; press SAVE; VFX-SD will prompt for disk location.

**Important:** Gotek emulates a **read-only** floppy unless write-protect is disabled. If you want to save to the HFE disk:
- Check Gotek firmware settings (some firmware supports write-back to HFE; others require "write-enable" jumper or button).
- **Safer workflow:** Use MIDI SysEx to back up edited patches (see below) rather than writing back to HFE (preserves original HFE integrity).

---

## Browsing and auditioning patches

### Via VFX-SD front panel

1. **Load disk** (see above).
2. **Press PROGRAM** or **BANK** button on VFX-SD.
3. **Select patch** — Use data wheel or +/- buttons to navigate.
4. **Play patch** — VFX-SD keyboard or MIDI input (via Roland UM-1, MIDI ch 9 per studio layout).

### Via MIDI (from DAW or controller)

1. **Connect Roland UM-1** — USB to computer, DIN MIDI OUT to VFX-SD MIDI IN.
2. **Set VFX-SD MIDI channel** — Primary ch **9** (per `midi-device-layout.md`); verify on VFX-SD menu.
3. **Send MIDI notes** from DAW/controller (e.g., Studio One External Instrument, Maschine 3).
4. **Send MIDI Program Change** messages to switch patches remotely.

---

## Backing up patches via MIDI SysEx

**Why SysEx backup?** If you edit patches on VFX-SD, save them via MIDI SysEx to your computer. This preserves changes without modifying the original HFE files.

### Prerequisites

- **Roland UM-1** (HW-014) connected: USB to computer, DIN MIDI to VFX-SD MIDI IN + OUT (bidirectional).
- **SysEx librarian software:**
  - **macOS:** SysEx Librarian (free; [snoize.com/SysExLibrarian](https://snoize.com/SysExLibrarian))
  - **Windows:** MIDI-OX (free; [midiox.com](http://www.midiox.com))
  - **Linux:** `amidi` (command-line), KMidimon (GUI)

### Backup procedure

1. **Open SysEx librarian** on computer.
2. **Set MIDI port** — Select Roland UM-1 as MIDI IN/OUT.
3. **On VFX-SD:** Navigate to **DISK** or **UTILITY** menu → **MIDI DUMP** or **TRANSMIT** (check VFX-SD manual for exact menu path).
4. **Select dump type:**
   - **Single sound** — Dumps one patch.
   - **Bank** — Dumps entire bank (multiple patches).
   - **All data** — Dumps all user patches, sequences, effects (full backup).
5. **Initiate dump on VFX-SD** — Press ENTER or TRANSMIT.
6. **SysEx librarian receives data** — Data appears in librarian window.
7. **Save SysEx file** — File → Save → `<patch-name>.syx` or `<bank-name>.syx`.

**Recommended folder:** `Ensoniq/ensoniq-vfx-sd/SysEx Backups/<date>/` (create if needed; this folder is for user-edited patches, not original HFE media).

### Restore procedure (loading SysEx back to VFX-SD)

1. **Open SysEx librarian** → Load `.syx` file.
2. **Select MIDI port** — Roland UM-1.
3. **On VFX-SD:** Navigate to **RECEIVE** or **LOAD SYSEX** menu (check manual).
4. **SysEx librarian:** Click **Play** or **Send** button.
5. **VFX-SD receives data** — Patch/bank loads into memory or disk.

---

## Troubleshooting

### Gotek does not display disk list

- **USB drive not FAT32:** Reformat USB drive to FAT32 (< 32GB capacity).
- **HFE files in wrong location:** Check firmware docs for folder support; try placing HFE files in USB root.
- **Gotek firmware not installed:** Reflash Gotek with HxC or FlashFloppy firmware.

### VFX-SD says "Disk Error" or "No Disk"

- **Ribbon cable twisted or loose:** Check pin 1 alignment; reseat ribbon cable.
- **Gotek not powered:** Verify floppy power connector is attached.
- **HFE file corrupted:** Test with a known-good HFE file (e.g., factory OS disk: `VFX_SD_OS.img` converted to HFE).

### Cannot save patches to Gotek disk

- **Gotek is read-only by default:** Check firmware settings for write-enable mode.
- **Safer workflow:** Use MIDI SysEx to back up edited patches instead of writing to HFE (preserves original HFE integrity).

### MIDI SysEx dump fails or times out

- **MIDI cable reversed:** VFX-SD MIDI OUT → UM-1 MIDI IN; VFX-SD MIDI IN → UM-1 MIDI OUT (bidirectional).
- **MIDI channel mismatch:** Verify VFX-SD MIDI channel matches UM-1 port (channel doesn't matter for SysEx, but verify connection).
- **SysEx librarian not receiving:** Check MIDI port selection; try "Monitor MIDI" mode to verify data flow.

### Patches sound wrong after loading disk

- **Disk is for wrong Ensoniq model:** VFX-SD disks are not compatible with Mirage, EPS, etc. Verify disk is VFX-SD format.
- **Disk is blank or corrupted:** Try a different HFE file; verify file size (~880 KB for 3.5" DD).

---

## HFE file management

### Converting IMG to HFE (if needed)

If you have `.img` files (e.g., `VFX_SD_OS.img`, `VFX_SD_Library.img`) and need HFE:

1. **Download HxC Floppy Emulator Software** — [hxc2001.com/download](https://hxc2001.com/download)
2. **Open HxC Software Tools** → Load `.img` file.
3. **Export as HFE** — File → Export → HFE format.
4. **Copy HFE to USB drive.**

**Important:** Always work from a **copy** of the original IMG file; never modify originals.

### Creating a working copy of HFE files

If you want to experiment with disk conversion or renaming:

1. **Create folder:** `Ensoniq/ensoniq-vfx-sd/VFX-SD Backup Working/`
2. **Copy HFE files** to working folder (do not move originals).
3. **Document changes** in `vfx-sd-disk-manifest.md` (add "Working copy" column or notes).

---

## Related documentation

- **VFX-SD disk manifest:** `Cursor Docs/inventories/vfx-sd-disk-manifest.md`
- **Ensoniq context:** `Cursor Docs/context/ensoniq-context.md`
- **Ensoniq rules:** `Cursor Docs/context/rules/07-ensoniq-archival-media.md`
- **Hardware inventory:** `Cursor Docs/inventories/hardware-inventory.md` (HW-017: VFX-SD; HW-014: UM-1)
- **MIDI device layout:** `Cursor Docs/context/midi-device-layout.md` (VFX-SD via UM-1, ch 9)
- **Manuals reference:** `Cursor Docs/inventories/manuals-reference.md` (VFX-SD manuals + MIDI implementation)

---

## Quick reference card

| Task | Steps | Notes |
|------|-------|-------|
| **Load HFE disk** | 1. Insert USB in Gotek<br>2. Power on VFX-SD<br>3. Select disk on Gotek (up/down + SELECT)<br>4. Press DISK on VFX-SD | Gotek LED = disk mounted |
| **Browse patches** | 1. Press PROGRAM/BANK on VFX-SD<br>2. Use data wheel to navigate<br>3. Play via keyboard or MIDI (ch 9) | MIDI via Roland UM-1 |
| **SysEx backup** | 1. Connect UM-1 (bidirectional)<br>2. Open SysEx librarian<br>3. VFX-SD: MIDI DUMP → TRANSMIT<br>4. Save `.syx` file | Save to `SysEx Backups/` |
| **Restore SysEx** | 1. Open `.syx` in SysEx librarian<br>2. VFX-SD: RECEIVE mode<br>3. SysEx librarian: SEND | Loads patch/bank to VFX-SD |
| **Convert IMG→HFE** | 1. Open HxC Software Tools<br>2. Load `.img`<br>3. Export as HFE | Work from IMG **copy** |

---

*This workflow supports Studio Tech and Sound Design modes. Always preserve original HFE files; work from mirrored copies for experiments.*
