# Music Intelligence Roadmap

## Phase 0 — Existing MVP

- [x] Checksummed Traktor backup
- [x] Folder-based audio scan
- [x] Global BPM and windowed tempo sections
- [x] Key estimate and broad vibe tags
- [x] Loop-candidate heuristic
- [x] Explainable mix ranking
- [x] Exact duplicate report and keeper suggestion
- [x] S2 MK1 transition mapping JSON specification
- [x] Traktor Lab dashboard

## Phase 1 — Reliable catalog foundation

- [ ] SQLite catalog with schema migrations
- [ ] Incremental/resumable background scans
- [ ] File watcher and moved-file reconciliation
- [ ] Scan job status, cancellation, and logs
- [ ] Waveform/tempo-map visualization
- [ ] Metadata editing with preview and sidecar rollback
- [ ] Unit and fixture tests

## Phase 2 — Musical intelligence

- [ ] Downbeat and phrase-boundary detection
- [ ] Chord timeline and key-change detection
- [ ] Better tempo curves and confidence intervals
- [ ] Genre/mood/instrumentation embeddings
- [ ] Vocal/instrumental and clean-intro/outro detection
- [ ] Loop audition, rating, and persistent flags
- [ ] Transition suggestions by phrase, energy, and spectral overlap

## Phase 3 — Collection and performance integration

- [ ] Parse Traktor `collection.nml`
- [ ] Preserve cues, grids, comments, ratings, play counts, and stripes
- [ ] Collection diff viewer and export-to-copy
- [ ] Remix Deck/sample pack builder
- [ ] Visual controller mapping editor
- [ ] Import a known-good S2 MK1 `.tsi` as a device reference
- [ ] Compile and validate a version-specific `.tsi` export
- [ ] Mapping history, compare, and rollback

## Phase 4 — Duplicate and archive intelligence

- [ ] Acoustic fingerprint near-duplicate detection
- [ ] Detect lossy/lossless versions and alternate masters
- [ ] Project-family grouping across DAW exports and backups
- [ ] Keeper score: metadata, cue/grid data, bitrate, sample rate, artwork, recency, provenance
- [ ] Approval-based quarantine mover
- [ ] Undo manifest and restore command
- [ ] Archive policy profiles by file type

## Phase 5 — Cross-platform music OS

- [ ] Rekordbox, Serato, and Engine DJ adapters
- [ ] Hybrid text/filter/embedding search
- [ ] Set builder and performance timeline
- [ ] Transition Deck and Remix Deck templates
- [ ] Optional local model services
- [ ] Portable export bundles and health reports
