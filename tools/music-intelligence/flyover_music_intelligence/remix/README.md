# Remix Deck and Sample Pack Builder

Tools for creating Traktor Remix Sets from loop candidates, organizing samples into remix decks, and building complete sample packs.

## Overview

Traktor's Remix Decks provide a powerful way to perform with loops and samples. This module automates the creation of Remix Sets by:
- Converting loop candidates to remix cells
- Organizing cells into remix slots (4 cells per slot)
- Building complete remix decks (64 cells = 16 slots)
- Creating sample packs with multiple decks
- Auto-arranging by energy, key, BPM, or length
- Exporting to Traktor-compatible XML format

## Features

### RemixCell
Single sample/loop in a Remix Deck with:
- Audio file reference and time range
- BPM, key, and color coding
- Playback modes (one-shot, gate, sync)
- Automatic energy-to-color mapping
- Bar length calculation

### RemixSlot
Container for up to 4 cells with:
- Volume and filter controls
- Mute functionality
- Capacity management

### RemixDeckBuilder
Build complete Remix Decks (16 slots, 64 cells) with:
- Auto-assignment to available slots
- Arrangement strategies (energy, key, BPM)
- Slot usage statistics
- Loop candidate integration

### SamplePackBuilder
Create multi-deck sample packs with:
- Organization by key, energy, or bar length
- Pack statistics and metadata
- Batch export capabilities

### RemixSetExporter
Export to Traktor-compatible formats:
- XML Remix Set files (.trak)
- Pack metadata (JSON)
- Text previews
- Audio file references

## Usage

### Create Remix Deck from Track

```python
from flyover_music_intelligence.remix import build_remix_deck_from_track
from flyover_music_intelligence.models import TrackRecord, LoopCandidate

# Track with loop candidates
track = TrackRecord(
    path=Path("track.wav"),
    title="My Track",
    global_bpm=128.0,
    key="Am"
)

track.loop_candidates = [
    LoopCandidate(start_time=10.0, end_time=14.0, confidence=0.9, energy=0.7),
    LoopCandidate(start_time=20.0, end_time=24.0, confidence=0.85, energy=0.8),
]

# Build remix deck
deck = build_remix_deck_from_track(track, arrange_by='energy')

print(f"Deck: {deck.name}")
print(f"Cells: {deck.get_cell_count()}")
```

### Manual Deck Building

```python
from flyover_music_intelligence.remix import RemixDeckBuilder, RemixCell

deck = RemixDeckBuilder(name="Custom Deck")

# Add cells manually
cell1 = RemixCell(
    name="Kick Loop",
    audio_path=Path("kick.wav"),
    start_time=0.0,
    end_time=4.0,
    bpm=128.0,
    key="Am",
    color=3,  # Red
    one_shot=False,
    sync=True
)

deck.add_cell(cell1, slot_number=0)

# Add to specific slot
cell2 = RemixCell(
    name="Snare Hit",
    audio_path=Path("snare.wav"),
    start_time=0.0,
    end_time=0.5,
    bpm=128.0,
    one_shot=True  # One-shot mode
)

deck.add_cell(cell2, slot_number=0)  # Same slot as cell1

# Arrange by energy
deck.arrange_by_energy()
```

### Create Sample Pack from Catalog

```python
from flyover_music_intelligence.remix import build_sample_pack_from_catalog
from flyover_music_intelligence.library import Catalog

# Load catalog
catalog = Catalog()
tracks = catalog.search(
    bpm_min=120,
    bpm_max=130,
    vibe=["dark", "energetic"]
)

# Build sample pack organized by key
pack = build_sample_pack_from_catalog(
    tracks,
    pack_name="Dark Tech House Pack",
    organization='key'
)

# View statistics
stats = pack.get_pack_statistics()
print(f"Decks: {stats['decks']}")
print(f"Total Cells: {stats['total_cells']}")
print(f"Utilization: {stats['utilization']:.1%}")
```

### Sample Pack Organization Strategies

```python
from flyover_music_intelligence.remix import SamplePackBuilder

pack = SamplePackBuilder(
    name="My Pack",
    description="Organized sample collection"
)

# Organize by musical key
pack.organize_by_key(tracks)

# Or organize by energy level (low/mid/high)
pack.organize_by_energy(tracks, bins=3)

# Or organize by loop length
pack.organize_by_bars(tracks)
```

### Export Remix Sets

```python
from flyover_music_intelligence.remix import export_remix_deck, export_sample_pack

# Export single deck
output_path, preview = export_remix_deck(
    deck,
    Path("output/my-deck.trak"),
    preview=True
)

print(preview)  # Text preview of deck structure

# Export entire sample pack
paths, preview = export_sample_pack(
    pack,
    Path("output/packs/"),
    preview=True
)

print(f"Exported {len(paths)} files")
```

### Advanced: Custom Cell Configuration

```python
from flyover_music_intelligence.remix import RemixCell

# Gated cell (plays while held)
cell = RemixCell(
    name="Bass Stab",
    audio_path=Path("bass.wav"),
    start_time=5.0,
    end_time=7.0,
    bpm=128.0,
    gate=True,  # Gate mode
    sync=True
)

# One-shot cell (plays once)
cell = RemixCell(
    name="Vocal Phrase",
    audio_path=Path("vocal.wav"),
    start_time=10.0,
    end_time=14.0,
    bpm=128.0,
    one_shot=True,  # One-shot mode
    sync=False  # Don't sync to master
)
```

## Traktor Remix Set Format

Exported `.trak` files are XML with this structure:

```xml
<?xml version='1.0' encoding='utf-8'?>
<RemixSet Version="1">
  <Metadata>
    <Name>My Remix Deck</Name>
    <CreatedAt>2026-07-28T20:00:00</CreatedAt>
    <Generator>Flyover Music Intelligence 1.0.0</Generator>
  </Metadata>
  <Deck Slots="16">
    <Slot Number="0" Volume="0.75" Filter="0.00" Muted="false">
      <Cell Index="0" Name="Kick Loop" Color="3" OneShot="false" Gate="false" Sync="true">
        <Audio Path="kick.wav" StartTime="0.000000" EndTime="4.000000" BPM="128.00" Key="Am"/>
      </Cell>
      <Cell Index="1" Name="Snare Hit" Color="4" OneShot="true" Gate="false" Sync="true">
        <Audio Path="snare.wav" StartTime="0.000000" EndTime="0.500000" BPM="128.00" Key="Am"/>
      </Cell>
    </Slot>
  </Deck>
</RemixSet>
```

## Color Coding

Cells are automatically color-coded based on energy level:

| Energy Range | Color  | Code |
|--------------|--------|------|
| 0.0 - 0.2    | Blue   | 0    |
| 0.2 - 0.35   | Purple | 1    |
| 0.35 - 0.5   | Pink   | 2    |
| 0.5 - 0.65   | Red    | 3    |
| 0.65 - 0.75  | Orange | 4    |
| 0.75 - 0.85  | Yellow | 5    |
| 0.85 - 1.0   | Green  | 6    |

## Statistics and Monitoring

```python
# Deck statistics
deck = RemixDeckBuilder()
# ... add cells ...

stats = deck.get_slot_usage()
print(f"Used slots: {stats['used']}/16")
print(f"Full slots: {stats['full']}")
print(f"Empty slots: {stats['empty']}")
print(f"Total cells: {stats['total_cells']}/64")
print(f"Utilization: {stats['utilization']:.1%}")

# Pack statistics
pack = SamplePackBuilder("Pack")
# ... add decks ...

stats = pack.get_pack_statistics()
print(f"Decks: {stats['decks']}")
print(f"Total cells: {stats['total_cells']}")
print(f"Total capacity: {stats['total_capacity']}")

for deck_stats in stats['deck_stats']:
    print(f"  {deck_stats['name']}: {deck_stats['total_cells']} cells")
```

## Arrangement Strategies

### By Energy
Arranges cells from low to high energy across slots. Good for progressive mixing.

```python
deck.arrange_by_energy()
```

### By Key
Groups harmonically compatible cells together. Good for harmonic mixing.

```python
deck.arrange_by_key()
```

### By BPM
Arranges cells by tempo. Good for tempo-based transitions.

```python
deck.arrange_by_bpm()
```

### By Time
Preserves original chronological order from track. Good for maintaining musical narrative.

```python
deck = build_remix_deck_from_track(track, arrange_by='time')
```

## Sample Pack Organization

### By Key
Creates one deck per musical key. Perfect for harmonic mixing workflows.

```python
pack.organize_by_key(tracks)
# Results in: "Key: Am", "Key: Cm", "Key: Em", etc.
```

### By Energy
Creates decks for different energy levels:
- 2 bins: Low Energy / High Energy
- 3 bins: Low / Mid / High Energy
- 4 bins: Low / Mid / High / Peak Energy

```python
pack.organize_by_energy(tracks, bins=3)
```

### By Bar Length
Creates decks for different loop lengths:
- Short Loops (0-2 bars)
- Medium Loops (2-4 bars)
- Long Loops (4-8 bars)
- Extra Long Loops (8+ bars)

```python
pack.organize_by_bars(tracks)
```

## Workflow Integration

### From Audio Analysis

```python
from flyover_music_intelligence.analysis import AnalysisPipeline
from flyover_music_intelligence.remix import build_remix_deck_from_track

# Analyze track
pipeline = AnalysisPipeline()
track = pipeline.analyze(Path("song.wav"))

# Build remix deck from detected loops
deck = build_remix_deck_from_track(track, arrange_by='energy')

# Export
export_remix_deck(deck, Path("output/song-loops.trak"))
```

### From Catalog Search

```python
from flyover_music_intelligence.library import Catalog
from flyover_music_intelligence.remix import build_sample_pack_from_catalog

catalog = Catalog()

# Find tracks with specific characteristics
tracks = catalog.search(
    bpm_min=125,
    bpm_max=135,
    key="Am",
    vibe=["dark", "hypnotic"]
)

# Build themed sample pack
pack = build_sample_pack_from_catalog(
    tracks,
    "Hypnotic Tech House",
    organization='energy'
)

# Export
export_sample_pack(pack, Path("output/packs/hypnotic/"))
```

## Best Practices

1. **Quality First**: Use high-confidence loop candidates (>0.8)
2. **Consistent BPM**: Group similar tempos for better sync
3. **Harmonic Mixing**: Organize by key for seamless transitions
4. **Energy Progression**: Arrange by energy for dynamic sets
5. **Bar Alignment**: Use 2, 4, 8, or 16 bar loops for best results
6. **Test First**: Use preview before exporting to Traktor
7. **Backup**: Keep original audio files safe
8. **Metadata**: Add descriptive names and pack descriptions

## Troubleshooting

### Empty Slots
If deck has many empty slots, increase loop candidate confidence threshold or adjust detection settings.

### Bar Miscalculation
Ensure `global_bpm` is accurate. Bar calculations depend on tempo.

### Missing Audio Files
Remix Sets reference original audio files. Ensure paths are correct and files are accessible.

### Traktor Import Issues
Verify XML structure with preview before import. Check Traktor version compatibility.

## Related Documentation

- `flyover_music_intelligence/analysis/` - Loop detection and analysis
- `flyover_music_intelligence/library/` - Track cataloging and search
- `flyover_music_intelligence/models/records.py` - TrackRecord and LoopCandidate
- `Cursor Docs/architecture/music-intelligence-architecture.md` - System architecture
- `Cursor Docs/roadmaps/music-intelligence-roadmap.md` - Development roadmap
