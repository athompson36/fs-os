# Flyover Studio OS — Authoritative rules (index)

This file is the **entry point** for all binding studio rules. The AI agent **must** follow these documents. **Do not edit** this file or anything under `Cursor Docs/context/rules/` **unless the studio owner explicitly approves** a rules change (see `Cursor Docs/context/rules/00-agent-mandate-and-change-control.md`).

## Rule modules (read in order for onboarding)

| # | Module | Scope |
|---|--------|--------|
| 00 | [`rules/00-agent-mandate-and-change-control.md`](rules/00-agent-mandate-and-change-control.md) | **Mandatory:** change control, what agents may not do, relationship to `.cursor/rules/` |
| 01 | [`rules/01-studio-core-safety-and-documentation.md`](rules/01-studio-core-safety-and-documentation.md) | Identity, binary safety, documentation standards, repository map |
| 02 | [`rules/02-operating-modes.md`](rules/02-operating-modes.md) | Librarian, Studio Tech, Sound Design, Songwriting, Session Prep |
| 03 | [`rules/03-librarian-inventories-and-plugins.md`](rules/03-librarian-inventories-and-plugins.md) | Manifests, naming, plugin cleanup, validation |
| 04 | [`rules/04-studio-tech-hardware-midi-and-layout.md`](rules/04-studio-tech-hardware-midi-and-layout.md) | Physical studio, cabling, MIDI topology and channels |
| 05 | [`rules/05-sound-design.md`](rules/05-sound-design.md) | Plinky, HeadRush, Zynthian, Joué, Guitar Pro MIDI, plugin chains |
| 06 | [`rules/06-songwriting-projects-and-notation.md`](rules/06-songwriting-projects-and-notation.md) | Voice, options, GP8, scratch pads, `Projects/` |
| 07 | [`rules/07-ensoniq-archival-media.md`](rules/07-ensoniq-archival-media.md) | VFX-SD, Mirage, immutable disk images |
| 08 | [`rules/08-workflows-templates-and-dashboard.md`](rules/08-workflows-templates-and-dashboard.md) | Procedures, templates, local dashboard app |
| 09 | [`rules/09-secrets-licensing-and-git-policy.md`](rules/09-secrets-licensing-and-git-policy.md) | `.secrets/`, keys, git/cursorignore |

## Quick links (context, not duplicate rules)

- Project overview: `Cursor Docs/context/project-overview.md`
- MIDI layout: `Cursor Docs/context/midi-device-layout.md`
- Cursor pack README: `Cursor Docs/README.md`
