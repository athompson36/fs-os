# Keeper Scoring System

Comprehensive scoring system for determining which duplicate tracks to keep based on quality, metadata, performance metrics, and organization.

## Overview

The keeper scoring system evaluates tracks across four dimensions:
1. **Audio Quality** (30%): Format, bitrate, file size
2. **Metadata Completeness** (25%): Tags, analysis data
3. **Performance Metrics** (25%): DJ preparation work
4. **File Organization** (20%): Naming, directory structure

Each track receives a total score (0-100) with a recommendation: **keep**, **review**, or **remove**.

## Features

### Multi-Dimensional Scoring
- **Quality**: Format (FLAC > MP3), bitrate, file size
- **Metadata**: Core tags, extended tags, analysis completeness
- **Performance**: Loop candidates, tempo maps, cue points
- **Organization**: Filename quality, directory structure, path depth

### Weighted Scoring
- Configurable weights for each dimension
- Default: 30/25/25/20 split
- Produces total score 0-100

### Smart Recommendations
- **Keep** (≥70): High-quality track
- **Review** (50-69): Marginal track, needs manual review
- **Remove** (<50): Low-quality track, safe to remove

### Detailed Breakdowns
- Category scores (quality, metadata, performance, organization)
- Sub-category scores (format, bitrate, core metadata, etc.)
- Human-readable explanations

## Usage

### Basic Scoring

```python
from pathlib import Path
from flyover_music_intelligence.models import TrackRecord
from flyover_music_intelligence.duplicates import KeeperScorer

# Initialize scorer
scorer = KeeperScorer()

# Score a track
track = TrackRecord(
    path=Path("Music/Artist/Album/Track.flac"),
    title="Amazing Track",
    artist="Great Artist",
    album="Best Album",
    global_bpm=128.0,
    key="Am"
)

score = scorer.score(track)

print(f"Total Score: {score.total_score:.1f}/100")
print(f"Recommendation: {score.recommendation}")
print(f"Quality: {score.quality_score:.1f}/30")
print(f"Metadata: {score.metadata_score:.1f}/25")
```

### Score a Duplicate Group

```python
# Score multiple duplicates and rank them
tracks = [track1, track2, track3]

scores = scorer.score_group(tracks)

for i, score in enumerate(scores, 1):
    print(f"{i}. {score.track.path.name}: {score.total_score:.1f}")
```

### Recommend Keeper

```python
# Automatically recommend which to keep
keeper, duplicates = scorer.recommend_keeper(tracks)

print(f"Keep: {keeper.path}")
print(f"Remove: {[d.path for d in duplicates]}")
```

### Compare Two Tracks

```python
# Compare two specific tracks
result = scorer.compare(track_a, track_b)

print(f"Keep: {result['keep'].path}")
print(f"Remove: {result['remove'].path}")
print(f"Score difference: {result['score_difference']:.1f}")
print(f"Reasons: {', '.join(result['reasons'])}")
print(f"Confidence: {result['confidence']}")
```

### Format Score for Display

```python
from flyover_music_intelligence.duplicates import format_keeper_score

# Basic format
formatted = format_keeper_score(score)
print(formatted)

# Verbose format (with detailed breakdown)
verbose = format_keeper_score(score, verbose=True)
print(verbose)
```

## Scoring Dimensions

### Audio Quality (0-30 points)

Evaluates technical audio quality:

**Format Score (0-15 points):**
- Lossless (FLAC, WAV, AIFF): 15 points
- High-quality lossy (MP3, M4A): 10 points
- Low-quality lossy (WMA, OGG): 7.5 points

**Bitrate Score (0-10 points):**
- Lossless formats: 10 points
- 320kbps: 10 points
- 256kbps: 8 points
- 192kbps: 6 points
- 128kbps: 4 points
- <128kbps: 2 points

**File Size (0-5 points):**
- >50MB: 5 points (very high quality)
- >20MB: 4 points (high quality)
- >10MB: 3 points (good quality)
- >5MB: 2 points (acceptable)
- <5MB: 1 point (low quality)

```python
from flyover_music_intelligence.duplicates.scoring import QualityScorer

scorer = QualityScorer()
score, breakdown = scorer.score(track)

print(f"Format: {breakdown['format']:.1f}")
print(f"Bitrate: {breakdown['bitrate']:.1f}")
print(f"Size: {breakdown['size']:.1f}")
```

### Metadata Completeness (0-25 points)

Evaluates metadata quality and completeness:

**Core Metadata (0-10 points):**
- Title: 4 points (bonus 0.5 if not filename)
- Artist: 3 points
- Album: 2 points

**Extended Metadata (0-8 points):**
- Genre tags: 0-3 points
- Mood tags: 0-2 points
- Vibe tags: 0-3 points

**Analysis Metadata (0-5 points):**
- BPM: 2 points
- Key: 2 points
- Analyzed timestamp: 1 point

**Tag Quality (0-2 points):**
- Penalties for:
  - All caps titles (-0.5)
  - "Unknown" or "Track" in title (-0.5)
  - File extension in title (-0.5)

```python
from flyover_music_intelligence.duplicates.scoring import MetadataScorer

scorer = MetadataScorer()
score, breakdown = scorer.score(track)

print(f"Core: {breakdown['core']:.1f}")
print(f"Extended: {breakdown['extended']:.1f}")
print(f"Analysis: {breakdown['analysis']:.1f}")
print(f"Quality: {breakdown['quality']:.1f}")
```

### Performance Metrics (0-25 points)

Evaluates DJ preparation work:

**Loop Candidates (0-10 points):**
- 8+ loops: 10 points
- 5-7 loops: 8 points
- 3-4 loops: 6 points
- 1-2 loops: 4 points

**Tempo Map (0-8 points):**
- >10 points: 8 points (complex tempo changes)
- 6-10 points: 6 points
- 2-5 points: 4 points
- 1 point: 2 points

**Analysis Completeness (0-7 points):**
- BPM analyzed: 2 points
- Key analyzed: 2 points
- Energy/brightness: 2 points
- Has timestamp: 1 point

```python
from flyover_music_intelligence.duplicates.scoring import PerformanceScorer

scorer = PerformanceScorer()
score, breakdown = scorer.score(track)

print(f"Loops: {breakdown['loops']:.1f}")
print(f"Tempo: {breakdown['tempo']:.1f}")
print(f"Analysis: {breakdown['analysis']:.1f}")
```

### File Organization (0-20 points)

Evaluates file naming and location:

**Filename Quality (0-10 points):**
- Starts at 10, penalties for:
  - All lowercase/uppercase (-2)
  - Excessive numbers (-2)
  - Many underscores (-1)
  - Too short (<5 chars) or long (>100) (-2/-1)
  - Junk patterns ("copy", "(1)", "untitled") (-3)

**Directory Structure (0-7 points):**
- Bonus for organized keywords (music, library, dj)
- Penalty for dump directories (downloads, desktop, temp)

**Path Depth (0-3 points):**
- Ideal: 5-8 levels (e.g., /home/user/Music/Artist/Album/track.mp3): 3 points
- Acceptable: 4-9 levels: 2 points
- Marginal: 3-10 levels: 1 point
- Poor: <3 or >10 levels: 0 points

```python
from flyover_music_intelligence.duplicates.scoring import OrganizationScorer

scorer = OrganizationScorer()
score, breakdown = scorer.score(track)

print(f"Filename: {breakdown['filename']:.1f}")
print(f"Directory: {breakdown['directory']:.1f}")
print(f"Depth: {breakdown['depth']:.1f}")
```

## Configuration

### Custom Weights

```python
# Prioritize audio quality
scorer = KeeperScorer(
    quality_weight=0.50,      # 50%
    metadata_weight=0.20,     # 20%
    performance_weight=0.20,  # 20%
    organization_weight=0.10  # 10%
)

# Prioritize DJ preparation work
scorer = KeeperScorer(
    quality_weight=0.20,
    metadata_weight=0.20,
    performance_weight=0.40,
    organization_weight=0.20
)
```

### Individual Scorers

Use individual scorers for specific evaluations:

```python
from flyover_music_intelligence.duplicates.scoring import (
    QualityScorer,
    MetadataScorer,
    PerformanceScorer,
    OrganizationScorer
)

# Evaluate only quality
quality_scorer = QualityScorer()
quality_score, breakdown = quality_scorer.score(track)

# Evaluate only metadata
metadata_scorer = MetadataScorer()
metadata_score, breakdown = metadata_scorer.score(track)
```

## Integration Examples

### With Duplicate Detection

```python
from flyover_music_intelligence.duplicates import (
    ExactDuplicateDetector,
    KeeperScorer
)

# Find duplicates
detector = ExactDuplicateDetector()
groups = detector.find_duplicates(tracks)

# Score each group
scorer = KeeperScorer()

for group in groups:
    # Get tracks from group
    group_tracks = [t for t in tracks if t.path in group.tracks]
    
    # Recommend keeper
    keeper, duplicates = scorer.recommend_keeper(group_tracks)
    
    print(f"Keep: {keeper.path}")
    for dup in duplicates:
        print(f"  Remove: {dup.path}")
```

### With Catalog

```python
from flyover_music_intelligence.library import Catalog
from flyover_music_intelligence.duplicates import KeeperScorer

catalog = Catalog()
scorer = KeeperScorer()

# Score entire catalog
tracks = catalog.search(limit=10000)

low_scores = []
for track in tracks:
    score = scorer.score(track)
    if score.recommendation == 'remove':
        low_scores.append((track, score))

# Review low-scoring tracks
for track, score in sorted(low_scores, key=lambda x: x[1].total_score):
    print(f"{track.path}: {score.total_score:.1f}")
```

### Batch Scoring

```python
# Score many tracks efficiently
def batch_score_tracks(tracks, batch_size=1000):
    scorer = KeeperScorer()
    
    all_scores = []
    for i in range(0, len(tracks), batch_size):
        batch = tracks[i:i+batch_size]
        scores = [scorer.score(t) for t in batch]
        all_scores.extend(scores)
    
    return all_scores

scores = batch_score_tracks(large_track_list)
```

## Output Format

### KeeperScore Object

```python
@dataclass
class KeeperScore:
    track: TrackRecord                # Track being scored
    total_score: float                # 0-100
    quality_score: float              # 0-30
    metadata_score: float             # 0-25
    performance_score: float          # 0-25
    organization_score: float         # 0-20
    breakdown: dict[str, dict]        # Detailed sub-scores
    recommendation: str               # 'keep', 'review', 'remove'
```

### Formatted Output

```python
formatted = format_keeper_score(score, verbose=True)
```

Output:
```
Track: Amazing Track - Artist.flac
Total Score: 78.5/100
Recommendation: KEEP

Score Breakdown:
  Quality:      27.0/30
  Metadata:     22.5/25
  Performance:  18.0/25
  Organization: 16.0/20

Detailed Breakdown:
  Quality:
    format: 15.0
    bitrate: 10.0
    size: 5.0
  Metadata:
    core: 9.5
    extended: 8.0
    analysis: 5.0
    quality: 2.0
  Performance:
    loops: 8.0
    tempo: 6.0
    analysis: 7.0
  Organization:
    filename: 9.0
    directory: 7.0
    depth: 3.0
```

### Comparison Output

```python
result = scorer.compare(track_a, track_b)
```

Returns:
```python
{
    'keep': track_a,
    'remove': track_b,
    'keep_score': 78.5,
    'remove_score': 42.3,
    'score_difference': 36.2,
    'reasons': [
        'Better audio quality',
        'More complete metadata',
        'More DJ preparation work'
    ],
    'confidence': 'high'
}
```

## Best Practices

### Recommendation Guidelines

1. **Keep (≥70)**: Clear keeper, remove others
2. **Review (50-69)**: Manual review recommended
3. **Remove (<50)**: Safe to remove if higher-scoring duplicate exists

### Manual Review Cases

Always manually review:
- Close scores (<10 point difference)
- Different file locations (one in DJ library, one in archive)
- Tracks with substantial DJ work (many loops/cues)
- Unique edits or versions

### Scoring Strategies

**For Archive Libraries:**
```python
# Prioritize quality over preparation
scorer = KeeperScorer(
    quality_weight=0.40,
    metadata_weight=0.30,
    performance_weight=0.10,
    organization_weight=0.20
)
```

**For DJ Libraries:**
```python
# Prioritize preparation work
scorer = KeeperScorer(
    quality_weight=0.25,
    metadata_weight=0.20,
    performance_weight=0.35,
    organization_weight=0.20
)
```

**For Metadata Cleanup:**
```python
# Prioritize metadata completeness
scorer = KeeperScorer(
    quality_weight=0.20,
    metadata_weight=0.40,
    performance_weight=0.20,
    organization_weight=0.20
)
```

## Implementation Details

### Score Calculation

Total score formula:
```python
total = (
    quality_score * (quality_weight * 100 / 30) +
    metadata_score * (metadata_weight * 100 / 25) +
    performance_score * (performance_weight * 100 / 25) +
    organization_score * (organization_weight * 100 / 20)
)
```

### Bitrate Detection

Automatically extracts bitrate from filename patterns:
- `320kbps`, `320k`, `320`
- Regex: `(\d{3})k?b?p?s?`

### Format Priorities

Lossless > High-quality lossy > Low-quality lossy:
- FLAC, WAV, AIFF, ALAC: 30/30
- MP3, M4A, AAC: 20/30
- OGG, WMA: 15-18/30

## Testing

Comprehensive test suite with 36 tests:

```bash
python3 -m pytest tests/music_intelligence/test_keeper_scoring.py -v
# ✅ 36 passed
```

Tests cover:
- All four scoring dimensions
- Custom weights
- Group scoring and recommendations
- Comparison logic
- Format extraction
- Edge cases

## Future Enhancements

### Phase 4 Completion
- Integration with quarantine workflow
- Batch processing optimization
- Score history tracking

### Phase 5
- Machine learning quality detection
- Audio fingerprint quality scoring
- User preference learning
- Advanced metadata validation

## Related Documentation

- `flyover_music_intelligence/duplicates/detector.py` - Duplicate detection
- `flyover_music_intelligence/models/records.py` - TrackRecord data model
- `Cursor Docs/workflows/duplicate-review-and-quarantine.md` - Workflow guide
- `Cursor Docs/architecture/music-intelligence-architecture.md` - System architecture
