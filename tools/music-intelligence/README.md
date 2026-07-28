# Flyover Music Intelligence

Local-first music library intelligence for Flyover Studio OS. Provides audio analysis, mix recommendations, controller mapping, and DJ library integration—all without cloud dependencies.

## Features

### Audio Analysis
- BPM detection (global and dynamic tempo)
- Key detection
- Energy, brightness, danceability analysis
- Downbeat and phrase boundary detection
- Chord detection
- Vocal/instrumental classification
- Genre, mood, and instrumentation classification

### Mix Recommendations
- Compatibility scoring based on tempo, key, energy
- Phrase-aware transition suggestions
- Spectral overlap analysis
- Explainable recommendations

### Controller Mapping
- **Visual Web Editor**: Interactive mapping creation at http://localhost:5050
- JSON-based mapping specifications
- TSI import/export (Traktor binary format)
- Multi-layer support (modifier contexts)
- Real-time validation and conflict detection

### DJ Library Integration
- Traktor `collection.nml` parsing and export
- Metadata preservation (cues, grids, ratings, play counts)
- Collection diffing
- Round-trip workflow (import → modify → export)

### Library Cataloging
- SQLite-backed track catalog
- Incremental scanning
- Multi-criteria search (BPM, key, vibe, genre, mood)
- Background scan jobs with progress tracking

## Installation

```bash
cd tools/music-intelligence
pip install -e .

# With audio analysis support
pip install -e ".[audio]"

# With development tools
pip install -e ".[dev]"
```

## Quick Start

### Visual Controller Mapping Editor

```bash
# Start the web-based editor
flyover-mapping-editor

# Open http://localhost:5050
# - Click controls in the diagram
# - Configure bindings in the inspector
# - Add layers for modifier contexts
# - Validate and export to JSON or TSI
```

### Audio Analysis

```python
from flyover_music_intelligence.analysis import AnalysisPipeline, AdvancedAnalyzer
from flyover_music_intelligence.models import TrackRecord
from pathlib import Path

# Basic analysis
pipeline = AnalysisPipeline()  # Requires audio_analyzer
record = pipeline.analyze(Path("track.wav"))

print(f"BPM: {record.global_bpm}")
print(f"Key: {record.key}")
print(f"Energy: {record.energy}")

# Advanced analysis
analyzer = AdvancedAnalyzer()
downbeats = analyzer.detect_downbeats(Path("track.wav"))
phrases = analyzer.detect_phrases(Path("track.wav"))
chords = analyzer.detect_chords(Path("track.wav"))
```

### Mix Recommendations

```python
from flyover_music_intelligence.recommendations import MixEngine, TransitionEngine
from flyover_music_intelligence.library import Catalog

# Load catalog
catalog = Catalog()
target_track = catalog.get_by_path(Path("current-track.wav"))

# Get mix recommendations
engine = MixEngine()
recommendations = engine.recommend(target_track, catalog.search(), limit=10)

for rec in recommendations:
    print(f"{rec.candidate_track.title}: {rec.score:.2f}")
    print(f"  Reasons: {', '.join(rec.reasons)}")

# Get phrase-aware transitions
transition_engine = TransitionEngine()
next_track = recommendations[0].candidate_track

transitions = transition_engine.suggest_transitions(
    outgoing=target_track,
    incoming=next_track
)

for transition in transitions:
    print(f"Transition at {transition.outgoing_time:.1f}s")
    print(f"  {transition.outgoing_phrase_type} → {transition.incoming_phrase_type}")
    print(f"  Score: {transition.score:.2f}")
```

### Controller Mapping (Programmatic)

```python
from flyover_music_intelligence.controllers import (
    ControllerMap, ControlBinding, MappingCompiler, import_tsi, export_tsi
)

# Create mapping
mapping = ControllerMap(
    name="My S2 Mapping",
    controller="Traktor Kontrol S2 MK1",
    version="1.0.0"
)

# Add default layer binding
mapping.add_binding(ControlBinding(
    control="deck-a-play",
    gesture="press",
    command="Play/Pause",
    interaction="toggle"
))

# Add shift layer binding
mapping.add_binding(ControlBinding(
    control="deck-a-play",
    gesture="press",
    command="Jump to Start",
    interaction="trigger",
    condition="M1=1"
))

# Export to TSI
export_tsi(mapping, Path("mappings/custom.tsi"))

# Import existing TSI
existing = import_tsi(Path("mappings/factory.tsi"))
```

### Traktor Library Integration

```python
from flyover_music_intelligence.integrations import TraktorAdapter
from pathlib import Path

adapter = TraktorAdapter()

# Parse Traktor collection
tracks = adapter.parse_collection(Path("Traktor/collection.nml"))

print(f"Found {len(tracks)} tracks")

# Diff two collections
diff = adapter.diff_collections(
    Path("Traktor/collection-old.nml"),
    Path("Traktor/collection-new.nml")
)

print(f"Added: {diff['summary']['added']}")
print(f"Removed: {diff['summary']['removed']}")
print(f"Modified: {diff['summary']['modified']}")

# Export modified collection
modified_tracks = [...]  # TrackRecord objects
output_path, backup_path = adapter.export_with_backup(
    modified_tracks,
    Path("Traktor/collection.nml"),
    backup_dir=Path("Traktor/backups")
)
```

### Library Cataloging

```python
from flyover_music_intelligence.library import Catalog, Scanner
from pathlib import Path

# Initialize catalog
catalog = Catalog(db_path=Path("catalog.db"))

# Scan for audio files
scanner = Scanner(catalog)
job = scanner.scan(
    root_path=Path("Music"),
    incremental=True,
    progress_callback=lambda done, total, path: print(f"{done}/{total}: {path.name}")
)

# Search catalog
results = catalog.search(
    bpm_min=120,
    bpm_max=130,
    key="Am",
    vibe=["dark", "energetic"],
    limit=50
)

for track in results:
    print(f"{track.title} - {track.artist}")
    print(f"  BPM: {track.global_bpm}, Key: {track.key}")
```

## Package Structure

```
flyover_music_intelligence/
├── analysis/           # Audio analysis (DSP + semantic)
│   ├── interfaces.py   # Abstract base classes
│   ├── pipeline.py     # Analysis orchestration
│   ├── advanced.py     # Downbeats, phrases, chords
│   └── semantic.py     # Genre, mood, instrumentation
├── recommendations/    # Mix compatibility
│   ├── engine.py       # Mix recommendation engine
│   └── transitions.py  # Phrase-aware transitions
├── library/            # Cataloging and scanning
│   ├── catalog.py      # SQLite-backed catalog
│   ├── schema.py       # Database schema
│   └── scanner.py      # Incremental file scanner
├── controllers/        # Mapping tools
│   ├── models.py       # Data models
│   ├── compiler.py     # Validation and compilation
│   ├── tsi_format.py   # TSI parser/compiler
│   └── mapping_editor.py  # Web-based editor
├── integrations/       # DJ platform adapters
│   ├── base.py         # Adapter interface
│   ├── traktor.py      # Traktor adapter
│   ├── traktor_parser.py   # NML parser
│   └── traktor_exporter.py # NML exporter
├── duplicates/         # Duplicate detection (Phase 4)
│   └── service.py      # Fingerprinting and scoring
└── models/             # Shared data models
    └── records.py      # TrackRecord, LoopCandidate, etc.
```

## Documentation

- **Controller Mapping Editor**: `flyover_music_intelligence/controllers/MAPPING_EDITOR.md`
- **TSI Format**: `flyover_music_intelligence/controllers/TSI_FORMAT.md`
- **Architecture**: `Cursor Docs/architecture/music-intelligence-architecture.md`
- **Roadmap**: `Cursor Docs/roadmaps/music-intelligence-roadmap.md`
- **Workflows**:
  - `Cursor Docs/workflows/controller-mapping-studio.md`
  - `Cursor Docs/workflows/duplicate-review-and-quarantine.md`

## Testing

```bash
# Run all tests
pytest tests/

# Run specific test suite
pytest tests/music_intelligence/test_tsi_format.py -v

# Run with coverage
pytest tests/ --cov=flyover_music_intelligence --cov-report=html
```

## Development Status

### Completed (Phases 1-3)
- ✅ SQLite catalog and incremental scanner
- ✅ Advanced audio analysis (downbeats, phrases, chords)
- ✅ Semantic analysis (genre, mood, instrumentation)
- ✅ Phrase-aware transition suggestions
- ✅ Traktor collection parsing and export
- ✅ Visual controller mapping editor
- ✅ TSI import and compilation

### In Progress (Phase 3)
- Remix Deck/Sample Pack Builder
- Mapping History and Rollback

### Planned (Phases 4-5)
- Duplicate detection (exact, near, project-family)
- Keeper scoring and quarantine workflow
- Multi-platform adapters (Serato, Rekordbox, Engine DJ)
- Workflow automation
- Performance optimization

## MVP Implementation

The existing MVP in `tools/traktor-library/` provides:
- Checksummed Traktor backup
- Audio scan (BPM, key, vibe, loops)
- Mix recommendations
- Exact duplicate detection
- Tempo-map planning
- S2 MK1 JSON mapping spec

## Design Principles

1. **Local-First**: All processing happens locally, no cloud dependencies
2. **Non-Destructive**: Never modifies source audio files
3. **Portable**: JSON-based configurations (version-controllable)
4. **Extensible**: Plugin architecture for analyzers and adapters
5. **Explainable**: Recommendations include reasoning
6. **Safe**: Automatic backups, undo workflows, validation

## Requirements

- Python 3.10+
- Optional: `librosa` for audio analysis (install with `[audio]` extra)
- Optional: Flask for mapping editor web UI

## License

MIT License

## Contributing

See `CHANGELOG.md` for development history and feature tracking.
