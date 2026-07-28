# Traktor library, analysis, and archive workflow

## Purpose

Use `tools/traktor-library/` to back up Traktor state, analyze tracks, recommend mixes and loop regions, and prepare safe duplicate-cleanup reports.

## Safety

- Source audio, projects, Traktor collections, and settings are never deleted or overwritten.
- Backups include a SHA-256 manifest.
- Duplicate results are proposals only: review, then move candidates to a quarantine folder with rollback notes.
- Unknown Traktor/controller versions remain `TBD`.

## Sequence

1. Create a Traktor backup before collection or mapping work.
2. Scan selected music roots into a JSON catalog.
3. Review tracks with low BPM stability and generate tempo maps.
4. Generate mix recommendations and review flagged loop candidates by ear.
5. Scan selected drives for exact duplicates.
6. Approve a quarantine move manifest before changing any files.
7. Build controller mappings from a known-good S2 MK1 `.tsi` export and the mapping JSON specification.

## Verified vs inferred

- File hashes, sizes, dates, paths, and readable tags are verified from disk.
- BPM, key, vibe, compatibility, and loop quality are estimates and must be auditioned.
