# Where license keys are stored

**Do not put license keys in committed markdown** (inventories, README, context files).

## Local file (this machine only)

- **Path:** `.secrets/license-keys.md` (folder at repo root)
- **Git:** `.secrets/` is listed in `.gitignore` — it will **not** be committed.
- **Cursor:** `.secrets/` is in `.cursorignore` — contents are **not** indexed for AI context.

Create the folder and file once if missing:

```bash
mkdir -p .secrets
# edit .secrets/license-keys.md
```

## Inventory cross-reference

- Software row **SW-001** (Guitar Pro 8) stays in `software-inventory.md` **without** the key; the key lives only in `.secrets/license-keys.md`.
