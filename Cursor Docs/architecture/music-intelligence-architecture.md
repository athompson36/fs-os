# Music Intelligence Architecture

## Purpose

Flyover Music Intelligence is the local-first subsystem that turns audio files, DJ collections, controller mappings, and production projects into a searchable and safely maintainable knowledge base.

## Design principles

1. **Source media is immutable by default.** Analysis reads files; exports and renders go to new destinations.
2. **Plan before action.** Metadata updates, quantization, collection changes, and duplicate moves first produce reviewable plans.
3. **Backups are checksummed.** Traktor settings and collection archives include manifests.
4. **One canonical track identity.** Paths are locations, not identity; future identity combines hashes, acoustic fingerprints, and provenance.
5. **Explain recommendations.** Mix scores include human-readable reasons and suggested transition techniques.
6. **Version controller mappings.** JSON is canonical; proprietary exports are generated only through validated adapters.

## Components

| Component | Responsibility | Current state |
|---|---|---|
| Traktor backup | Timestamped ZIP + SHA-256 manifest | MVP implemented |
| Audio scanner | BPM, dynamic tempo sections, key, broad vibe, loops | MVP implemented |
| Tempo/quantization planner | Stable vs dynamic grid recommendation | MVP implemented |
| Mix engine | Tempo/key/energy/vibe compatibility | MVP implemented |
| Semantic vibe engine | Genre, mood, era, instrumentation, embeddings | Scaffold |
| Phrase/downbeat/chord analysis | Musical structure for transition planning | Scaffold |
| Loop/sample finder | Detect and flag clean reusable regions | MVP heuristic; advanced scaffold |
| Duplicate manager | Exact hashes and keeper recommendation | MVP implemented |
| Near-duplicate manager | Acoustic fingerprints, alternate renders, project families | Scaffold |
| Quarantine workflow | Approved move manifest and undo | Scaffold |
| Controller Mapping Studio | Visual bindings, modifiers, validation, history | JSON editor MVP; visual scaffold |
| Traktor collection adapter | Parse/diff/export `collection.nml` while preserving performance metadata | Scaffold |
| Cross-DJ adapters | Rekordbox, Serato, Engine DJ export views | Scaffold |

## Data flow

```text
Selected folders/drives
  -> file inventory
  -> metadata + hashes + acoustic fingerprint
  -> DSP analysis
  -> semantic analysis
  -> canonical catalog
  -> recommendations / loop review / duplicate review
  -> approved export plans
  -> Traktor collection copy, controller map, quarantine move, or rendered audio copy
```

## Safety boundaries

- No automatic deletion.
- No in-place collection rewrite.
- No destructive quantization.
- No fabricated `.tsi` identifiers.
- Every future move or rewrite operation must include preview, destination, manifest, and rollback instructions.
