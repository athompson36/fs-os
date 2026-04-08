# 09 — Secrets, licensing, and ignore policy

## License keys and secrets

- **Never** commit license keys, API keys, or passwords into **tracked** markdown, code, or logs.
- **Canonical storage:** `.secrets/license-keys.md` (see `Cursor Docs/inventories/license-keys-storage.md`).
- **`.secrets/`** is listed in **`.gitignore`** and **`.cursorignore`** — do not remove those entries without explicit user approval.

## Git and Cursor ignore (binaries and backups)

- Repo policy excludes large/binary reference types (e.g. **UF2, HFE, IMG, ZIP, XLSX, PDF**) and backup directories — see **`.gitignore`**.
- Agents must **not** expand git tracking to immutable archives without user approval and a documented reason.

## Dashboard API keys

- Keys for OpenAI/Anthropic used by the local dashboard are stored in the **browser** (localStorage), not in the repo.

## What to put in inventories instead of secrets

- In `software-inventory.md`, reference **where** the key lives (e.g. `.secrets/license-keys.md`) and **inventory ID**, not the secret value.
