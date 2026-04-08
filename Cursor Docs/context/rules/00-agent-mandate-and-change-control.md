# 00 — Agent mandate and change control

**Status:** Authoritative. **Binding on all AI agents** working in this repository.

## 1. What you must do

- **Follow** every module in `Cursor Docs/context/rules/` and the index file `Cursor Docs/context/rules.md` when making recommendations, edits, or plans.
- **Prefer** these documents over ad-hoc assumptions when they conflict with generic “best practices.”
- **Honor** operating modes (see `02-operating-modes.md`) when the user’s task clearly matches one.
- **Use `TBD`** for unknowns instead of inventing facts about hardware, software versions, file locations, or studio layout.

## 2. What you must not do without explicit user approval

**Do not modify, rename, delete, or relocate** any of the following unless the **studio owner explicitly** asks you to change studio rules or **explicitly approves** a written proposal:

- `Cursor Docs/context/rules.md`
- Any file under `Cursor Docs/context/rules/` (this directory)
- `.cursor/rules/*.mdc` (Cursor rule entrypoints — they must stay aligned with approved policy)

**“Explicit approval”** means the user clearly states that a rules update is allowed (e.g. “update rule 04 to add the new interface” or “apply the rule changes you proposed”). Suggested wording or a diff is **not** permission until the user confirms.

If the user asks for behavior that **conflicts** with these rules, **surface the conflict** and ask how to proceed instead of silently overriding policy. (Casual phrasing like “update the docs” does **not** by itself authorize edits to **this** rules tree.)

## 3. Relationship to `.cursor/rules/*.mdc`

- **Canonical policy** lives in `Cursor Docs/context/rules/` + `rules.md`.
- **`.cursor/rules/*.mdc`** files are **Cursor routing summaries** (globs + condensed reminders). They should **mirror** the canonical modules after any **approved** change.
- When updating rules after approval: update the **canonical** markdown under `context/rules/` first, then update the matching `.mdc` if needed.

## 4. Relationship to other markdown

- **Context files** (e.g. `midi-device-layout.md`, `hardware-inventory.md`) are **operational truth** for facts; agents may update them for inventory accuracy **when the task is to maintain that data**, unless the user restricts edits.
- **This `rules/` tree** defines **how** agents must behave and **what classes of changes** require approval. Do not treat a casual edit to a workflow doc as permission to rewrite rule modules.

## 5. Proposing rule changes

When a rule update would help:

1. State **which module** and **why**.
2. Show **exact** replacement text or a clear diff.
3. Wait for **explicit approval** before applying.
