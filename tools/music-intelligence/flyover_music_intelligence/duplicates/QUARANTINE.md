# Quarantine Workflow

Safe duplicate removal workflow with manifest-based operations and full undo capability. Never permanently deletes files without explicit confirmation and review.

## Overview

The quarantine workflow provides a safety net for duplicate removal:
1. **Move** (don't delete) duplicates to quarantine directory
2. **Generate** detailed manifest for review
3. **Verify** file integrity with hash checking
4. **Restore** if needed (full undo)
5. **Delete** permanently only after review period

## Safety Principles

- **Non-destructive**: Files moved, not deleted
- **Reversible**: Full undo capability with hash verification
- **Manifest-based**: Every operation tracked
- **Hash-verified**: Integrity checks before restore/delete
- **Dry-run**: Test operations without changes

## Features

### Quarantine Operations
- Move files to quarantine directory
- Preserve original filenames
- Track keeper files and scores
- Generate unique manifest IDs
- Support batch operations

### Manifest System
- JSON-based manifest files
- Detailed entry tracking (paths, hashes, sizes, scores)
- Summary statistics (file count, total size)
- Reversibility tracking
- Operation type logging

### Verification & Safety
- SHA256 hash computation
- Integrity verification before operations
- Corruption detection
- Missing file detection
- Occupied location checks

### Management Features
- List all quarantines
- Get quarantine statistics
- Verify integrity
- Restore selected quarantines
- Permanent deletion (with safeguards)

## Usage

### Basic Quarantine

```python
from pathlib import Path
from flyover_music_intelligence.duplicates import QuarantineManager

# Initialize manager
manager = QuarantineManager(quarantine_dir=Path("/path/to/quarantine"))

# Quarantine files
duplicate_files = [
    Path("library/track1_copy.mp3"),
    Path("library/track2_duplicate.mp3")
]

manifest = manager.quarantine_files(
    files=duplicate_files,
    reason="duplicate",
    operation="duplicate-removal"
)

print(f"Quarantined {len(manifest.entries)} files")
print(f"Manifest ID: {manifest.manifest_id}")
```

### Quarantine with Keeper Information

```python
# Include keeper paths and scores
keepers = [
    Path("library/track1_original.flac"),
    Path("library/track2_original.flac")
]

scores = [35.2, 42.8]  # Keeper scores for duplicates

manifest = manager.quarantine_files(
    files=duplicate_files,
    reason="duplicate",
    keeper_paths=keepers,
    scores=scores,
    operation="duplicate-removal"
)

# Each entry now has keeper info
for entry in manifest.entries:
    print(f"Quarantined: {entry.original_path}")
    print(f"Keeper: {entry.keeper_path}")
    print(f"Score: {entry.score}")
```

### Dry Run

```python
# Test without actually moving files
manifest = manager.quarantine_files(
    files=duplicate_files,
    reason="duplicate",
    dry_run=True
)

print(f"Would quarantine {len(manifest.entries)} files")
# Files remain in original locations
```

### Restore Files

```python
# Restore from quarantine (undo)
results = manager.restore_files(manifest.manifest_id)

print(f"Restored: {len(results['restored'])}")
print(f"Failed: {len(results['failed'])}")

for path in results['restored']:
    print(f"  ✓ {path}")

for failure in results['failed']:
    print(f"  ✗ {failure['path']}: {failure['error']}")
```

### Verify Integrity

```python
# Check quarantine integrity
results = manager.verify_quarantine(manifest.manifest_id)

print(f"Verified: {len(results['verified'])}")
print(f"Missing: {len(results['missing'])}")
print(f"Corrupted: {len(results['corrupted'])}")

for corrupted in results['corrupted']:
    print(f"  Corrupted: {corrupted['path']}")
    print(f"    Expected: {corrupted['expected_hash']}")
    print(f"    Actual: {corrupted['actual_hash']}")
```

### Permanent Deletion

```python
# Delete permanently (requires explicit confirmation)
results = manager.delete_quarantine(
    manifest.manifest_id,
    permanent=True,      # Must be True
    verify_hash=True     # Verify before deletion
)

print(f"Deleted: {len(results['deleted'])}")
print(f"Failed: {len(results['failed'])}")

# Manifest now marked as non-reversible
manifest = manager.get_manifest(manifest.manifest_id)
print(f"Reversible: {manifest.reversible}")  # False
```

### List and Manage

```python
# List all quarantines
manifests = manager.list_quarantines()

for manifest in manifests:
    print(f"{manifest.manifest_id}: {manifest.operation}")
    print(f"  Files: {manifest.stats['total_files']}")
    print(f"  Size: {manifest.stats['total_size_mb']:.2f} MB")
    print(f"  Reversible: {manifest.reversible}")

# Get statistics
stats = manager.get_stats()

print(f"Total manifests: {stats['total_manifests']}")
print(f"Total files: {stats['total_files']}")
print(f"Total size: {stats['total_size_mb']:.2f} MB")
print(f"Reversible: {stats['reversible_manifests']}")
```

### Format Manifest

```python
from flyover_music_intelligence.duplicates import format_manifest

# Basic format
print(format_manifest(manifest))

# Verbose format (with entry details)
print(format_manifest(manifest, verbose=True))
```

Output:
```
Quarantine Manifest: quarantine_20240101_120000_abc12345
Created: 2024-01-01T12:00:00
Operation: duplicate-removal
Reversible: True

Statistics:
  Files: 3
  Total Size: 15.50 MB

Entries:
  1. track1_copy.mp3
     Original: /library/track1_copy.mp3
     Quarantine: /quarantine/files/quarantine_20240101_120000_abc12345/track1_copy.mp3
     Reason: duplicate
     Size: 5.20 MB
     Keeper: /library/track1_original.flac
     Score: 35.2
```

## Manifest Structure

### QuarantineManifest

```python
@dataclass
class QuarantineManifest:
    manifest_id: str              # Unique ID (quarantine_YYYYMMDD_HHMMSS_hash)
    created_at: str               # ISO timestamp
    operation: str                # Operation type
    entries: list[QuarantineEntry]  # Quarantined files
    stats: dict                   # Summary statistics
    reversible: bool              # Can be undone
```

### QuarantineEntry

```python
@dataclass
class QuarantineEntry:
    original_path: Path           # Original location
    quarantine_path: Path         # Quarantine location
    reason: str                   # Why quarantined
    quarantine_date: str          # When quarantined
    file_hash: str                # SHA256 hash
    file_size: int                # Size in bytes
    keeper_path: Optional[Path]   # Keeper file (if duplicate)
    score: Optional[float]        # Keeper score
    metadata: dict                # Additional metadata
```

## Integration Examples

### With Duplicate Detection

```python
from flyover_music_intelligence.duplicates import (
    ExactDuplicateDetector,
    KeeperScorer,
    QuarantineManager
)

# Find duplicates
detector = ExactDuplicateDetector()
groups = detector.find_duplicates(tracks)

# Score each group
scorer = KeeperScorer()

# Quarantine duplicates
manager = QuarantineManager(Path("/quarantine"))

for group in groups:
    group_tracks = [t for t in tracks if t.path in group.tracks]
    keeper, duplicates = scorer.recommend_keeper(group_tracks)
    
    # Quarantine duplicates
    dup_paths = [d.path for d in duplicates]
    keeper_paths = [keeper.path] * len(dup_paths)
    scores = [scorer.score(d).total_score for d in duplicates]
    
    manifest = manager.quarantine_files(
        files=dup_paths,
        reason="duplicate",
        keeper_paths=keeper_paths,
        scores=scores
    )
    
    print(f"Quarantined {len(dup_paths)} duplicates of {keeper.path.name}")
```

### With Catalog

```python
from flyover_music_intelligence.library import Catalog
from flyover_music_intelligence.duplicates import QuarantineManager

catalog = Catalog()
manager = QuarantineManager(Path("/quarantine"))

# Find low-quality tracks
low_quality = []
for track in catalog.search(limit=10000):
    score = scorer.score(track)
    if score.recommendation == 'remove':
        low_quality.append(track.path)

# Quarantine low-quality tracks
manifest = manager.quarantine_files(
    files=low_quality,
    reason="low-quality",
    operation="quality-cleanup"
)
```

## Workflow Examples

### Safe Duplicate Removal Workflow

```python
# 1. Find and quarantine duplicates
manifest = manager.quarantine_files(duplicate_files, reason="duplicate")

# 2. Review manifest
print(format_manifest(manifest, verbose=True))

# 3. Verify integrity
results = manager.verify_quarantine(manifest.manifest_id)
assert len(results['corrupted']) == 0

# 4. Wait for review period (e.g., 7 days)
import time
time.sleep(7 * 24 * 60 * 60)  # In production

# 5. Final verification
results = manager.verify_quarantine(manifest.manifest_id)

# 6. Delete permanently if OK
if len(results['corrupted']) == 0 and len(results['missing']) == 0:
    manager.delete_quarantine(manifest.manifest_id, permanent=True)
```

### Batch Quarantine with Review

```python
# Quarantine multiple groups
manifests = []

for group in duplicate_groups:
    manifest = manager.quarantine_files(
        files=group['duplicates'],
        keeper_paths=group['keepers'],
        scores=group['scores']
    )
    manifests.append(manifest)

# Review all manifests
for manifest in manifests:
    print(f"\n{manifest.manifest_id}")
    print(format_manifest(manifest, verbose=True))

# User review...

# Restore specific manifests
for manifest_id in manifests_to_restore:
    manager.restore_files(manifest_id)

# Delete approved manifests
for manifest_id in manifests_to_delete:
    manager.delete_quarantine(manifest_id, permanent=True)
```

### Dry Run + Review + Execute

```python
# 1. Dry run to preview
manifest = manager.quarantine_files(
    files=duplicate_files,
    reason="duplicate",
    dry_run=True
)

print(f"Would quarantine {len(manifest.entries)} files")
print(f"Total size: {manifest.stats['total_size_mb']:.2f} MB")

# 2. User confirms...

# 3. Execute for real
manifest = manager.quarantine_files(
    files=duplicate_files,
    reason="duplicate"
)

print(f"Quarantined {len(manifest.entries)} files")
```

## Directory Structure

```
quarantine_dir/
├── manifests/
│   ├── quarantine_20240101_120000_abc12345.json
│   ├── quarantine_20240101_130000_def67890.json
│   └── ...
└── files/
    ├── quarantine_20240101_120000_abc12345/
    │   ├── track1_copy.mp3
    │   ├── track2_duplicate.mp3
    │   └── ...
    ├── quarantine_20240101_130000_def67890/
    │   └── ...
    └── ...
```

## Safety Features

### Hash Verification

All operations verify file integrity:

```python
# Computed on quarantine
file_hash = manager._compute_hash(file_path)  # SHA256

# Verified on restore
results = manager.restore_files(manifest_id, verify_hash=True)

# Verified on delete
results = manager.delete_quarantine(manifest_id, verify_hash=True)
```

### Occupied Location Check

Restore fails if original location occupied:

```python
results = manager.restore_files(manifest_id)

for failure in results['failed']:
    if 'already occupied' in failure['error']:
        print(f"Cannot restore {failure['path']}: location in use")
```

### Irreversible Operations

After permanent deletion, restore is blocked:

```python
manager.delete_quarantine(manifest_id, permanent=True)

# Manifest marked non-reversible
manifest = manager.get_manifest(manifest_id)
assert manifest.reversible is False

# Restore fails
try:
    manager.restore_files(manifest_id)
except ValueError as e:
    print(f"Cannot restore: {e}")  # "not reversible"
```

### Dry Run Everything

All operations support dry run:

```python
# Quarantine dry run
manager.quarantine_files(files, dry_run=True)

# Restore dry run
manager.restore_files(manifest_id, dry_run=True)

# Files never moved
```

## Best Practices

### Review Period

1. Quarantine duplicates
2. Wait 7-30 days
3. Verify no issues
4. Delete permanently

### Regular Verification

```python
# Daily verification
for manifest in manager.list_quarantines():
    if manifest.reversible:
        results = manager.verify_quarantine(manifest.manifest_id)
        if results['corrupted'] or results['missing']:
            print(f"⚠️  Integrity issue: {manifest.manifest_id}")
```

### Backup Before Quarantine

```python
# Backup catalog before quarantine
catalog.backup(Path("/backups/catalog_before_quarantine.db"))

# Quarantine
manifest = manager.quarantine_files(files, reason="duplicate")

# If issues, restore catalog and quarantine
```

### Incremental Quarantine

```python
# Process in batches
batch_size = 100

for i in range(0, len(duplicate_files), batch_size):
    batch = duplicate_files[i:i+batch_size]
    manifest = manager.quarantine_files(batch, reason="duplicate")
    print(f"Batch {i//batch_size + 1}: {len(batch)} files")
```

## Error Handling

```python
try:
    manifest = manager.quarantine_files(files, reason="duplicate")
except Exception as e:
    print(f"Quarantine failed: {e}")
    # Files remain in original locations

try:
    results = manager.restore_files(manifest_id)
    
    # Check for partial failures
    if results['failed']:
        print("Some files failed to restore:")
        for failure in results['failed']:
            print(f"  {failure['path']}: {failure['error']}")

except ValueError as e:
    print(f"Restore error: {e}")
```

## Testing

Comprehensive test suite with 29 tests:

```bash
python3 -m pytest tests/music_intelligence/test_quarantine.py -v
# ✅ 29 passed
```

Tests cover:
- Quarantine operations (basic, with keeper, dry run)
- Restore operations (basic, dry run, verification)
- Delete operations (permanent, safeguards)
- Manifest management (list, get, save/load)
- Verification (integrity, corruption, missing)
- Statistics and formatting
- Error conditions and edge cases

## Related Documentation

- `flyover_music_intelligence/duplicates/detector.py` - Duplicate detection
- `flyover_music_intelligence/duplicates/scoring.py` - Keeper scoring
- `flyover_music_intelligence/models/records.py` - TrackRecord model
- `Cursor Docs/workflows/duplicate-review-and-quarantine.md` - Complete workflow
- `Cursor Docs/architecture/music-intelligence-architecture.md` - System architecture
