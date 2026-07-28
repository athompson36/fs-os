# Ensoniq working-copy policy — Flyover Studio OS

Policy and procedure for creating **working copies** of Ensoniq backup media (HFE disk images, IMG files, CFG files) when you need to experiment, convert, or modify files.

## Core principle

**Original backup media is immutable.** All HFE, IMG, CFG, and ZIP files in the main backup folders (`Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/` and `Ensoniq/ensoniq-mirage/mirage-backup/`) are **read-only source media** and must never be modified, renamed, or deleted without explicit owner approval.

When you need to work with these files — for conversion, renaming, experimentation, or testing — **always create a working copy first**.

---

## When to create a working copy

Create a working copy when you need to:

- **Convert file formats** — e.g., IMG → HFE, HFE → other formats
- **Rename files** — e.g., standardize naming conventions, add metadata to filenames
- **Test disk images** — e.g., verify HFE compatibility with Gotek firmware versions
- **Experiment with disk structure** — e.g., reorganize folder structure, create custom disk collections
- **Extract data** — e.g., pull samples from Mirage HFE, extract patches from VFX-SD HFE
- **Modify configuration files** — e.g., edit `HXCSDFE.CFG` for different Gotek display settings

**Never do any of these operations on the original files in the main backup folders.**

---

## Working copy workflow

### Step 1: Create a working folder

Create a **mirrored folder** alongside the main backup folder:

#### For VFX-SD:

```
Ensoniq/
  ensoniq-vfx-sd/
    VFX-SD Backup/              ← Original (read-only)
    VFX-SD Backup Working/      ← Working copy folder (create this)
```

#### For Mirage:

```
Ensoniq/
  ensoniq-mirage/
    mirage-backup/              ← Original (read-only)
    mirage-backup-working/      ← Working copy folder (create this)
```

**Create the folder:**

```bash
mkdir "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup Working"
# or
mkdir "Ensoniq/ensoniq-mirage/mirage-backup-working"
```

### Step 2: Copy files (not move)

**Copy** (do not move) files from the original backup folder to the working folder:

```bash
# Copy all HFE files from VFX-SD backup to working folder
cp "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/ATW/"*.hfe "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup Working/"

# Copy specific file
cp "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/VFX_SD_OS.img" "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup Working/"
```

**Important:**
- Use **copy** (`cp`), not **move** (`mv`). Originals must remain in place.
- Copy only the files you need to work with (not the entire backup folder, unless necessary).

### Step 3: Work in the working folder

Now you can safely:

- Convert files (e.g., `VFX_SD_OS.img` → `VFX_SD_OS.hfe` using HxC Software Tools)
- Rename files (e.g., `disk001.hfe` → `ATW-Factory-Bank-01.hfe`)
- Test files (e.g., load on Gotek to verify compatibility)
- Edit configuration files (e.g., adjust `HXCSDFE.CFG` display contrast)

**All operations happen in the working folder only.**

### Step 4: Document your changes

Update the relevant manifest to document what you did:

- **VFX-SD:** Add notes to `Cursor Docs/inventories/vfx-sd-disk-manifest.md`
- **Mirage:** Add notes to `Cursor Docs/inventories/mirage-disk-manifest.md`

**Example documentation:**

```markdown
## Working copy log

| Date | Operation | Files affected | Purpose | Notes |
|------|-----------|----------------|---------|-------|
| 2026-07-28 | Converted IMG→HFE | `VFX_SD_OS.img` → `VFX_SD_OS.hfe` | Create Gotek-compatible OS disk | Used HxC Software Tools v2.x; verified on Gotek |
| 2026-07-29 | Renamed HFE files | `disk001.hfe` → `ATW-Factory-Bank-01.hfe` | Standardize naming | Updated USB drive; tested on VFX-SD |
```

### Step 5: Preserve results (optional)

If your working copy produces valuable results (e.g., a new HFE file that works perfectly with Gotek), you can:

1. **Keep the working copy** — Leave it in the working folder for future use.
2. **Promote to backup** (with approval) — If the new file is essential (e.g., a corrected OS disk), ask the studio owner to approve moving it to the main backup folder.
3. **Archive the working folder** — If the work is complete, you can archive the working folder as a ZIP and document it in the manifest.

**Never overwrite original files** without explicit approval and a documented rollback plan.

---

## Forbidden operations (on original backup folders)

The following operations are **forbidden** on files in the main backup folders (`VFX-SD Backup/`, `mirage-backup/`):

- ❌ **Renaming files** — e.g., `mv disk001.hfe factory-bank.hfe`
- ❌ **Deleting files** — e.g., `rm disk001.hfe`
- ❌ **Overwriting files** — e.g., `cp new-disk.hfe disk001.hfe` (overwrites original)
- ❌ **Moving files** — e.g., `mv ATW/*.hfe Blanks/` (reorganizes originals)
- ❌ **Modifying files in place** — e.g., editing `HXCSDFE.CFG` directly in the backup folder
- ❌ **Converting files in place** — e.g., converting `VFX_SD_OS.img` → `VFX_SD_OS.hfe` and deleting the IMG

**All of these operations must happen in the working folder, not the original backup folder.**

---

## File integrity verification

### Before working with files

Verify file integrity before copying to working folder:

1. **Check file size** — Typical HFE = ~880 KB for Ensoniq 3.5" DD disk; IMG files vary by disk capacity.
2. **Verify file type** — Use `file` command (Linux/macOS) or check extension.
3. **Test load** — If possible, test-load the original HFE on Gotek to verify it's not corrupted before copying.

**Example:**

```bash
# Check file size
ls -lh "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/ATW/disk001.hfe"
# Output: -rw-r--r--  1 user  staff   880K Jul 28 10:00 disk001.hfe

# Check file type
file "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/ATW/disk001.hfe"
# Output: disk001.hfe: data
```

### After operations in working folder

Verify that your operations produced valid files:

1. **Check output file size** — Does the converted/renamed file have a reasonable size?
2. **Test load** — Load the new HFE file on Gotek; verify VFX-SD/Mirage can read it.
3. **Compare checksums** (optional) — If you renamed a file without modifying it, checksums should match.

**Example:**

```bash
# Generate checksum for original
md5sum "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup/ATW/disk001.hfe"
# Output: abc123def456... disk001.hfe

# Generate checksum for renamed file
md5sum "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup Working/ATW-Factory-Bank-01.hfe"
# Output: abc123def456... ATW-Factory-Bank-01.hfe

# Checksums match → rename was successful, no data corruption
```

---

## Rollback procedure

If an operation in the working folder goes wrong:

1. **Delete the working copy** — Remove the corrupted or incorrect files from the working folder.
2. **Re-copy from original** — Copy fresh files from the original backup folder.
3. **Try again** — Repeat the operation with corrected parameters or different tools.

**The original files are always safe** — you can always start over by re-copying from the backup folder.

---

## Working folder management

### When to clean up working folders

- **After successful promotion** — If working files were approved and moved to the main backup folder, delete the working folder (it's now redundant).
- **After archiving** — If working files were archived as ZIP and documented, delete the working folder to save space.
- **After failed experiments** — If the work didn't produce useful results, delete the working folder.

### When to keep working folders

- **Ongoing experiments** — If you're still iterating on conversions, renaming, or testing, keep the working folder.
- **Reference copies** — If you need quick access to modified versions of files (e.g., custom-named HFE files for a specific project), keep the working folder.

### How to archive working folders

If you want to preserve a working folder for future reference:

1. **Compress the folder** — Create a ZIP archive:

```bash
zip -r "VFX-SD-Backup-Working-2026-07-28.zip" "Ensoniq/ensoniq-vfx-sd/VFX-SD Backup Working/"
```

2. **Move the ZIP** — Store the archive in a safe location (e.g., `Ensoniq/ensoniq-vfx-sd/Working Archives/`).

3. **Document the archive** — Add a row to the manifest:

```markdown
## Working copy archives

| Archive name | Date | Contents | Purpose | Notes |
|--------------|------|----------|---------|-------|
| VFX-SD-Backup-Working-2026-07-28.zip | 2026-07-28 | Renamed HFE files, converted IMG files | Standardize naming, create Gotek-compatible OS disk | Extract to working folder if needed |
```

4. **Delete the working folder** — Free up space; you can extract the ZIP later if needed.

---

## Related documentation

- **VFX-SD disk manifest:** `Cursor Docs/inventories/vfx-sd-disk-manifest.md`
- **Mirage disk manifest:** `Cursor Docs/inventories/mirage-disk-manifest.md`
- **Gotek workflow:** `Cursor Docs/workflows/gotek-workflow.md` (includes IMG→HFE conversion instructions)
- **Ensoniq context:** `Cursor Docs/context/ensoniq-context.md`
- **Ensoniq rules:** `Cursor Docs/context/rules/07-ensoniq-archival-media.md` (authoritative immutable media policy)
- **Asset manifest workflow:** `Cursor Docs/workflows/asset-manifest-workflow.md` (general principles for working with immutable assets)

---

## Quick reference card

| Task | Original folder | Working folder | Notes |
|------|----------------|----------------|-------|
| **View files** | ✅ Yes (read-only) | ✅ Yes (read-only) | Safe to browse both |
| **Copy files** | ✅ Yes (copy to working) | ✅ Yes (copy from original) | Use `cp`, not `mv` |
| **Rename files** | ❌ **Forbidden** | ✅ Yes | Only in working folder |
| **Delete files** | ❌ **Forbidden** | ✅ Yes | Only in working folder |
| **Convert files** | ❌ **Forbidden** | ✅ Yes | Only in working folder |
| **Edit CFG files** | ❌ **Forbidden** | ✅ Yes | Only in working folder |
| **Test on Gotek** | ✅ Yes (safe; read-only) | ✅ Yes | Both are safe to test |

---

*This policy supports Librarian and Studio Tech modes. Always create working copies; never modify originals.*
