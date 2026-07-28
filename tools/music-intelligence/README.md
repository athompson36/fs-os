# Flyover Music Intelligence — Scaffold

This package is the long-term application layer for the Traktor Lab and broader Flyover Studio OS music-library features. It is deliberately local-first and non-destructive.

## Feature areas

- Traktor settings and collection backup/restore planning
- Audio cataloging and metadata normalization
- Dynamic BPM and tempo-map analysis
- Non-destructive quantization/render planning
- Key, chord, downbeat, phrase, energy, genre, mood, and vibe analysis
- Hybrid mix recommendations
- Loop/sample candidate detection and review flags
- Visual controller-mapping editor with versioned JSON specs and future `.tsi` adapters
- Exact, near-duplicate, and project-family detection
- Keeper scoring based on metadata, recency, quality, and performance data
- Review → quarantine → undo workflow
- Traktor/Serato/Rekordbox/Engine DJ adapters behind a common interface

## Status

The existing MVP remains in `tools/traktor-library/`. This directory defines the modular target architecture and stable interfaces for subsequent implementation. Scaffold methods raise `NotImplementedError` only where the capability is intentionally pending; no method deletes or overwrites media.

## Package layout

- `analysis/` — DSP and semantic analysis contracts
- `recommendations/` — compatibility and transition planning
- `library/` — catalog, metadata, and DJ-library adapters
- `duplicates/` — fingerprints, keeper scoring, and quarantine plans
- `controllers/` — device profiles, mappings, validation, export adapters
- `integrations/` — Traktor and other DJ-platform boundaries
- `models/` — shared typed records
- `schemas/` — portable JSON formats

See `Cursor Docs/architecture/music-intelligence-architecture.md` and `Cursor Docs/roadmaps/music-intelligence-roadmap.md`.

## Installation

```bash
cd tools/music-intelligence
pip install -e .
```

## Usage

### Analysis Pipeline

```python
from flyover_music_intelligence.analysis import AnalysisPipeline
from flyover_music_intelligence.models import TrackRecord

# Configure pipeline (MVP analyzer in tools/traktor-library/)
pipeline = AnalysisPipeline()  # Requires audio_analyzer instance

# Analyze a track
record = pipeline.analyze(Path("song.wav"), full_hash=True)
print(f"BPM: {record.global_bpm}, Key: {record.key}")
```

### Mix Recommendations

```python
from flyover_music_intelligence.recommendations import MixEngine

engine = MixEngine()
recommendations = engine.recommend(target_track, catalog, limit=10)

for rec in recommendations:
    print(f"{rec.candidate_track.path}: {rec.score:.2f}")
    print(f"  Reasons: {', '.join(rec.reasons)}")
```

### Controller Mapping

#### Visual Editor (Web UI)

```bash
# Start the web-based mapping editor
flyover-mapping-editor

# Or with custom settings
python -m flyover_music_intelligence.controllers.mapping_editor --host 0.0.0.0 --port 8080
```

Open http://localhost:5050 for:
- Interactive controller diagram
- Click-to-bind workflow
- Layer management (modifier contexts)
- Real-time validation
- Import/export JSON mappings

See `flyover_music_intelligence/controllers/MAPPING_EDITOR.md` for full documentation.

#### Programmatic API

```python
from flyover_music_intelligence.controllers import ControllerMap, ControlBinding, MappingValidator

mapping = ControllerMap("My S2 Mapping", "Traktor Kontrol S2 MK1", "1.0")
binding = ControlBinding("jog", "touch", "FX Unit 3 On", "hold")
mapping.add_binding(binding)

validator = MappingValidator()
warnings = validator.validate(mapping)
```

## Testing

```bash
pytest tests/
```

## Current MVP

The MVP implementation in `tools/traktor-library/traktor_tool.py` provides:
- Checksummed Traktor backup
- Audio scan (BPM, key, vibe, loops)
- Mix recommendations
- Exact duplicate detection
- Tempo-map planning
- S2 MK1 JSON mapping spec

## Roadmap

See `Cursor Docs/roadmaps/music-intelligence-roadmap.md` for 5-phase development plan.
