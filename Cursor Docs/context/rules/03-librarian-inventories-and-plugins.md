# 03 — Librarian: inventories, manifests, plugins

## Manifest and inventory fields (when applicable)

- Asset group name  
- Source path (must match real files on disk)  
- Asset type  
- Author/vendor  
- Dependencies (explicit when known, `TBD` when not)  
- Status (active, archived, deprecated, needs-review)  
- Do-not-edit warning for immutable source media  
- Notes  

## Naming conventions

- **Filenames:** lowercase, hyphen-separated (e.g. `plinky-pack-index.md`).
- **Inventory home:** `Cursor Docs/inventories/`.
- **`projects-index.md`** — row-per-project index for repo-root **`Projects/`**; keep in sync when folders are added or removed.
- **`hardware-inventory.md`** — row-per-item equipment; update serials, location, connection notes when gear moves.
- **`software-inventory.md`** — notation/production apps; update version fields on upgrades. **Never** paste license keys into tracked files — use **`.secrets/license-keys.md`** (see `Cursor Docs/inventories/license-keys-storage.md`).
- **One manifest per asset domain** (not one manifest per file).

## Plugin inventory rules

- **Single-row-per-plugin** in all inventories.
- Treat **VST3 Stereo** as the default keep-format unless documented otherwise.
- **Never delete plugins blindly.** Any cleanup proposal must include:
  1. A proposed plan  
  2. A manifest of specific changes  
  3. Rollback notes  
- Reference **`FS-Plugin-List/Flyover_Studios_Plugin_Cleanup_Strategy.md`** for the phased approach.

## Validation

- Manifest paths must match real files on disk.
- Dependencies must be explicit when known.
- Unknown metadata → **`TBD`**, not guesses.
- After generating a manifest, note what was **verified** vs **inferred**.

## Workflows

- **`Cursor Docs/workflows/asset-manifest-workflow.md`** — asset documentation.
- **`Cursor Docs/workflows/studio-project-intake.md`** — new subprojects under `Projects/`.
