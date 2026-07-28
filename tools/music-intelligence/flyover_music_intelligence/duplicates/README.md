# Duplicate Detection System

Comprehensive duplicate detection for audio libraries with three detection levels: exact, near, and project family matching.

## Overview

The duplicate detection system identifies:
1. **Exact Duplicates**: Byte-perfect identical files (hash-based)
2. **Near Duplicates**: Same audio, different encoding (fingerprint-based)
3. **Project Families**: Related files like stems, edits, versions

## Features

### Exact Duplicate Detection
- SHA256 or MD5 file hashing
- Byte-perfect match detection
- Handles copies across different locations
- Fast group-based detection

### Near Duplicate Detection  
- Audio fingerprinting (placeholder for chromaprint/acoustid)
- Perceptual similarity matching
- Detects re-encoded versions
- Different formats/bitrates

### Project Family Detection
- Edit/version detection (radio edit, club mix, etc.)
- Stem family identification (kick, bass, drums)
- Metadata similarity scoring
- Directory-based grouping

## Usage

### Exact Duplicate Detection

```python
from pathlib import Path
from flyover_music_intelligence.duplicates import ExactDuplicateDetector
from flyover_music_intelligence.models import TrackRecord

# Initialize detector
detector = ExactDuplicateDetector()

# Create track list
tracks = [
    TrackRecord(path=Path("track1.mp3"), title="Song"),
    TrackRecord(path=Path("track1_copy.mp3"), title="Song Copy"),
    TrackRecord(path=Path("track2.mp3"), title="Different"),
]

# Find duplicate groups
groups = detector.find_duplicates(tracks, compute_missing=True)

for group in groups:
    print(f"Duplicate group ({len(group.tracks)} files):")
    for track_path in group.tracks:
        print(f"  - {track_path}")
```

### Near Duplicate Detection

```python
from flyover_music_intelligence.duplicates import NearDuplicateDetector

# Initialize with custom threshold
detector = NearDuplicateDetector(similarity_threshold=0.85)

# Find near duplicates
matches = detector.find_duplicates(tracks, compute_missing=True)

for match in matches:
    print(f"Near duplicate:")
    print(f"  {match.track_a.path}")
    print(f"  {match.track_b.path}")
    print(f"  Similarity: {match.similarity:.2%}")
    print(f"  Reason: {match.reason}")
```

### Project Family Detection

```python
from flyover_music_intelligence.duplicates import ProjectFamilyDetector

detector = ProjectFamilyDetector()

# Find edit families
matches = detector.find_families(tracks)

for match in matches:
    print(f"Family relationship:")
    print(f"  {match.track_a.title}")
    print(f"  {match.track_b.title}")
    print(f"  Type: {match.match_type}")
```

### Comprehensive Scan

```python
from flyover_music_intelligence.duplicates import DuplicateDetectionService

# Enable all detection types
service = DuplicateDetectionService(
    detect_exact=True,
    detect_near=True,
    detect_families=True
)

# Scan library
results = service.scan(tracks)

print(f"Exact duplicate groups: {len(results['exact_groups'])}")
print(f"Near duplicate matches: {len(results['near_matches'])}")
print(f"Family matches: {len(results['family_matches'])}")

# Or get all matches combined
all_matches = service.get_all_duplicates(tracks)
```

## Detection Methods

### Exact Duplicates (Hash-Based)

Uses file hashing to detect identical files:

```python
detector = ExactDuplicateDetector(hash_algorithm='sha256')

# Compute hash for single file
file_hash = detector.compute_hash(Path("track.mp3"))

# Find pairs instead of groups
pairs = detector.find_pairs(tracks)
```

**Detects:**
- Exact file copies
- Same content, different filenames
- Files from different locations

### Near Duplicates (Fingerprint-Based)

Uses audio fingerprinting for perceptual matching:

```python
detector = NearDuplicateDetector(similarity_threshold=0.85)

# Compute fingerprint
fingerprint = detector.compute_fingerprint(track)

# Compare two fingerprints
similarity = detector.compare_fingerprints(fp1, fp2)
```

**Detects:**
- Re-encoded versions
- Different bitrates (320kbps vs 128kbps)
- Different formats (MP3 vs FLAC)
- Different sample rates

**Note:** Current implementation uses metadata as a proxy. Production version would use actual audio fingerprinting libraries like:
- Chromaprint/Acoustid
- Echoprint
- Audio hashing algorithms

### Project Families (Metadata/Naming)

Uses metadata and naming patterns:

```python
detector = ProjectFamilyDetector(similarity_threshold=0.7)

# Detect edit family (radio, club, extended)
match = detector.detect_edit_family(track1, track2)

# Detect stem family (kick, bass, drums)
stem_groups = detector.detect_stem_family(tracks)
```

**Detects:**

Edit/Version Families:
- Radio Edit
- Club Mix
- Extended Version
- Original Mix
- Remix
- VIP
- Bootleg

Stem Families:
- Kick
- Bass
- Drums
- Melody
- Vocal
- Synth
- Master

## Configuration

### Hash Algorithms

```python
# SHA256 (default, more secure)
detector = ExactDuplicateDetector(hash_algorithm='sha256')

# MD5 (faster, less secure)
detector = ExactDuplicateDetector(hash_algorithm='md5')
```

### Similarity Thresholds

```python
# Strict matching (default 0.85)
near_detector = NearDuplicateDetector(similarity_threshold=0.9)

# Looser matching
near_detector = NearDuplicateDetector(similarity_threshold=0.7)

# Family matching (default 0.7)
family_detector = ProjectFamilyDetector(similarity_threshold=0.8)
```

### Selective Detection

```python
# Only exact duplicates
service = DuplicateDetectionService(
    detect_exact=True,
    detect_near=False,
    detect_families=False
)

# Only families
service = DuplicateDetectionService(
    detect_exact=False,
    detect_near=False,
    detect_families=True
)
```

## Output Formats

### DuplicateGroup

```python
@dataclass
class DuplicateGroup:
    tracks: list[Path]           # Paths to duplicate tracks
    similarity: float            # Similarity score (0.0-1.0)
    duplicate_type: str          # 'exact', 'near', or 'family'
```

### DuplicateMatch

```python
@dataclass
class DuplicateMatch:
    track_a: TrackRecord         # First track
    track_b: TrackRecord         # Second track
    match_type: str              # 'exact', 'near', or 'family'
    similarity: float            # Similarity score
    reason: str                  # Explanation
    confidence: float            # Detection confidence
```

## Performance Considerations

### Large Libraries

For large libraries, process in batches:

```python
batch_size = 1000
for i in range(0, len(all_tracks), batch_size):
    batch = all_tracks[i:i+batch_size]
    results = service.scan(batch)
    process_results(results)
```

### Pre-computed Hashes

Store and reuse hashes:

```python
# Compute once
for track in tracks:
    if track.file_hash is None:
        track.file_hash = detector.compute_hash(track.path)
    
# Store in database
catalog.update(track)

# Later: use without recomputing
groups = detector.find_duplicates(tracks, compute_missing=False)
```

### Incremental Scanning

Only scan new/modified files:

```python
# Get tracks that need scanning
new_tracks = [t for t in tracks if t.file_hash is None]

# Scan only new
new_results = service.scan(new_tracks)

# Compare with existing catalog
all_tracks = existing_tracks + new_tracks
comprehensive_results = service.scan(all_tracks)
```

## Integration Examples

### With Catalog

```python
from flyover_music_intelligence.library import Catalog
from flyover_music_intelligence.duplicates import DuplicateDetectionService

catalog = Catalog()
tracks = catalog.search(limit=10000)

service = DuplicateDetectionService()
results = service.scan(tracks)

print(f"Found {len(results['exact_groups'])} exact duplicate groups")
```

### With Keeper Scoring

```python
from flyover_music_intelligence.duplicates import ExactDuplicateDetector

detector = ExactDuplicateDetector()
groups = detector.find_duplicates(tracks)

for group in groups:
    # Score each track in group
    scored = [(track, score_keeper(track)) for track in group]
    keeper = max(scored, key=lambda x: x[1])[0]
    duplicates = [t for t, _ in scored if t != keeper]
    
    print(f"Keep: {keeper.path}")
    print(f"Remove: {[d.path for d in duplicates]}")
```

## Best Practices

1. **Hash Storage**: Always store computed hashes in catalog
2. **Incremental Scanning**: Only scan new/modified files
3. **Threshold Tuning**: Adjust similarity thresholds for your library
4. **Batch Processing**: Process large libraries in batches
5. **Manual Review**: Always review results before deletion
6. **Backup First**: Backup before removing duplicates

## Future Enhancements

### Phase 4 (In Progress)
- ✅ Exact duplicate detection (hash-based)
- ✅ Near duplicate detection (fingerprint placeholder)
- ✅ Project family detection
- Keeper scoring (quality, metadata, performance)
- Quarantine workflow (safe removal with undo)

### Phase 5 (Planned)
- Real audio fingerprinting (Chromaprint integration)
- Machine learning similarity detection
- Parallel batch processing
- Advanced stem detection
- Version tree visualization

## Related Documentation

- `flyover_music_intelligence/models/records.py` - TrackRecord, DuplicateGroup
- `flyover_music_intelligence/library/catalog.py` - Track cataloging
- `Cursor Docs/workflows/duplicate-review-and-quarantine.md` - Workflow guide
- `Cursor Docs/architecture/music-intelligence-architecture.md` - System architecture
