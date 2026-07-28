"""Flyover Music Intelligence — Local-first music library knowledge base.

This package provides:
- Audio analysis (BPM, key, energy, vibe, loops)
- Mix recommendations (tempo, key, energy compatibility)
- Duplicate detection (exact hashes, near-duplicates, keeper scoring)
- Controller mapping studio (visual bindings, version control, TSI compilation)
- DJ library integration (Traktor, Rekordbox, Serato, Engine DJ adapters)

Design principles:
- Source media is immutable by default
- Plan before action (reviewable exports, not in-place rewrites)
- Backups are checksummed
- One canonical track identity
- Explainable recommendations
- Version controller mappings (JSON canonical, proprietary exports generated)

See: Cursor Docs/architecture/music-intelligence-architecture.md
"""

__version__ = "0.1.0"
