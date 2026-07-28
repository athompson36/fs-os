# Mapping History and Rollback System

Git-style version control for controller mappings with commits, branches, tags, and rollback.

## Overview

The Mapping History system provides comprehensive version control for controller mappings:
- **Commits**: Snapshot mappings with descriptive messages
- **Branches**: Experiment with changes on isolated branches
- **Tags**: Mark stable versions (e.g., `v1.0`, `stable`)
- **Rollback**: Revert to previous versions
- **Diff**: Compare versions to see what changed
- **Backup**: Export complete history for safekeeping

## Features

### Version Control
- Automatic snapshots on commit
- Parent-child version linkage
- Commit messages and authorship tracking
- Timestamp-based history

### Branch Management
- Create branches for experimental mappings
- Switch between branches
- Isolated branch commits
- Merge-ready structure

### Diff and Comparison
- Compare any two versions
- Detect added, removed, and modified bindings
- Track metadata changes (name, version, etc.)
- Human-readable diff format

### Rollback
- Go back one or multiple versions
- Checkout specific versions by ID or tag
- Safe version restoration

### Tags
- Tag important versions (releases, stable states)
- Quick access to tagged versions
- Multiple tags per version supported

## Usage

### Initialize History

```python
from pathlib import Path
from flyover_music_intelligence.controllers import MappingHistory

# Create history manager
history = MappingHistory(Path("mappings/.history"))
```

### Commit Changes

```python
from flyover_music_intelligence.controllers import ControllerMap, ControlBinding

# Create or modify mapping
mapping = ControllerMap(
    name="My S2 Mapping",
    controller="S2 MK1",
    version="1.0.0"
)

mapping.add_binding(ControlBinding(
    control="deck-a-sync",
    gesture="press",
    command="Sync",
    interaction="toggle"
))

# Commit with message
version_id = history.commit(
    mapping,
    message="Add sync button mapping",
    author="user"
)

print(f"Committed: {version_id}")
```

### View History

```python
# Get commit log (newest first)
versions = history.log(limit=10)

for version in versions:
    print(f"{version.version_id[:8]} - {version.message}")
    print(f"  Author: {version.author}")
    print(f"  Date: {version.get_timestamp_str()}")
    print()
```

### Checkout Previous Version

```python
# Load specific version
mapping = history.checkout(version_id)

# Or rollback 1 step
mapping = history.rollback(steps=1)

# Or rollback multiple steps
mapping = history.rollback(steps=3)
```

### Compare Versions

```python
# Compare two versions
diff = history.diff(version1_id, version2_id)

print(f"Added: {len(diff.added_bindings)}")
print(f"Removed: {len(diff.removed_bindings)}")
print(f"Modified: {len(diff.modified_bindings)}")

# Format diff as text
from flyover_music_intelligence.controllers import format_diff
print(format_diff(diff))
```

### Branch Management

```python
# Create experimental branch
history.create_branch("experimental")

# Switch to branch
history.switch_branch("experimental")

# Make changes on branch
mapping.add_binding(ControlBinding(...))
history.commit(mapping, "Experimental feature")

# Switch back to main
history.switch_branch("main")

# List all branches
branches = history.list_branches()
for name, version_id in branches.items():
    print(f"{name}: {version_id}")
```

### Tag Versions

```python
# Tag stable version
history.tag(version_id, "v1.0")
history.tag(version_id, "stable")

# Checkout tagged version
stable_version_id = history.get_tag("stable")
mapping = history.checkout(stable_version_id)
```

### Export Backup

```python
# Export complete history as compressed archive
backup_path = history.export_backup(Path("backups/"))

print(f"Backup saved: {backup_path}")
# Creates: backups/mapping_history_20260728_200000.tar.gz
```

## Workflow Examples

### Iterative Mapping Development

```python
history = MappingHistory(Path("mappings/.history"))

# Initial mapping
mapping = ControllerMap("S2 Basic", "S2 MK1", "0.1.0")
# ... add basic bindings ...
history.commit(mapping, "Initial basic mapping")

# Add transport controls
# ... add play, cue, sync ...
history.commit(mapping, "Add transport controls")

# Add FX controls
# ... add FX unit bindings ...
history.commit(mapping, "Add FX controls")

# Tag as stable
version_id = history.index['branches']['main']
history.tag(version_id, "v1.0")
```

### Experimental Features

```python
# Start experiment
history.create_branch("remix-deck-integration")
history.switch_branch("remix-deck-integration")

# Add experimental bindings
# ... add remix deck controls ...
history.commit(mapping, "WIP: Remix deck controls")

# If experiment fails, switch back
history.switch_branch("main")

# If experiment succeeds, tag it
history.switch_branch("remix-deck-integration")
history.tag(latest_version, "experimental-success")
```

### Version Recovery

```python
# Oops, made a mistake
mapping = history.rollback(steps=1)

# Save rolled-back version
history.commit(mapping, "Revert last change")

# Or go back to specific stable version
stable_id = history.get_tag("stable")
mapping = history.checkout(stable_id)
history.commit(mapping, "Restore stable version")
```

### Review Changes

```python
# Get last 5 commits
versions = history.log(limit=5)

# Compare current with previous
current = versions[0].version_id
previous = versions[1].version_id

diff = history.diff(previous, current)

print(format_diff(diff))
# Output:
# Added Bindings (2):
#   + deck-a-hotcue-1 (press) -> Set Hotcue 1
#   + deck-a-hotcue-2 (press) -> Set Hotcue 2
```

## Advanced Usage

### Format Log Output

```python
from flyover_music_intelligence.controllers import format_log

versions = history.log(limit=5)
print(format_log(versions))

# Output:
# commit abc123def456
# Branch: main
# Author: user
# Date:   2026-07-28 20:00:00
# Tags:   v1.0, stable
#
#     Add transport controls
#
# commit 789ghi012jkl
# Branch: main
# Author: user
# Date:   2026-07-28 19:55:00
#
#     Initial basic mapping
```

### Custom Diff Analysis

```python
diff = history.diff(v1, v2)

# Analyze specific changes
if 'version' in diff.metadata_changes:
    old_ver = diff.metadata_changes['version']['old']
    new_ver = diff.metadata_changes['version']['new']
    print(f"Version updated: {old_ver} -> {new_ver}")

# Check for FX-related changes
fx_added = [b for b in diff.added_bindings if 'FX' in b['command']]
if fx_added:
    print(f"Added {len(fx_added)} FX bindings")
```

### Branch Comparison

```python
# Get latest versions from each branch
main_version = history.index['branches']['main']
feature_version = history.index['branches']['feature']

# Compare branches
diff = history.diff(main_version, feature_version)

print(f"Feature branch adds {len(diff.added_bindings)} bindings")
print(f"Feature branch removes {len(diff.removed_bindings)} bindings")
```

### Automated Backups

```python
import schedule
from datetime import datetime

def backup_history():
    """Automated backup job."""
    backup_path = history.export_backup(Path("backups/"))
    print(f"[{datetime.now()}] Backup created: {backup_path}")

# Schedule daily backups
schedule.every().day.at("02:00").do(backup_history)
```

## History Storage Structure

```
mappings/.history/
├── index.json           # Branch/tag index
└── versions/
    ├── abc123def456.json   # Version snapshot
    ├── 789ghi012jkl.json
    └── ...
```

### index.json Format

```json
{
  "versions": ["abc123", "789ghi", "def456"],
  "branches": {
    "main": "def456",
    "experimental": "abc123"
  },
  "current_branch": "main",
  "tags": {
    "v1.0": "789ghi",
    "stable": "789ghi"
  }
}
```

### Version File Format

```json
{
  "version_id": "abc123def456",
  "timestamp": 1722200000.0,
  "message": "Add FX controls",
  "author": "user",
  "parent_id": "789ghi012jkl",
  "branch": "main",
  "tags": ["v1.0"],
  "mapping_data": {
    "name": "My Mapping",
    "controller": "S2 MK1",
    "version": "1.0.0",
    "bindings": [...]
  }
}
```

## Best Practices

1. **Commit Often**: Make small, focused commits with clear messages
2. **Use Branches**: Experiment on branches, keep main stable
3. **Tag Releases**: Mark stable versions with semantic version tags
4. **Write Good Messages**: Describe what changed and why
5. **Regular Backups**: Export history periodically
6. **Test Before Committing**: Validate mappings before committing
7. **Review Diffs**: Check what changed before major updates
8. **Rollback Safety**: Always rollback to known-good versions

## Integration with Mapping Editor

The visual mapping editor can integrate with history:

```python
from flyover_music_intelligence.controllers.mapping_editor import MappingEditorApp
from flyover_music_intelligence.controllers import MappingHistory

# In editor's save handler
def save_with_history(mapping, message):
    # Save to file
    save_mapping(mapping, "mappings/current.json")
    
    # Commit to history
    history = MappingHistory(Path("mappings/.history"))
    version_id = history.commit(mapping, message, author=current_user)
    
    return version_id
```

## Troubleshooting

### History Corruption
If index becomes corrupted, rebuild from versions:

```python
# Manually reconstruct index
versions_dir = Path("mappings/.history/versions")
version_files = sorted(versions_dir.glob("*.json"))

# Rebuild index based on file timestamps
# (implementation depends on corruption severity)
```

### Large History Size
Compress or archive old versions:

```python
# Export and remove old versions
backup = history.export_backup(Path("archives/"))

# Optionally: remove versions older than 6 months
# (keep index intact, just remove old version files)
```

### Branch Conflicts
When manually merging branches, use diff to guide resolution:

```python
main_id = history.index['branches']['main']
feature_id = history.index['branches']['feature']

diff = history.diff(main_id, feature_id)

# Manually resolve conflicts
# Create new mapping combining both
merged_mapping = create_merged_mapping(main_mapping, feature_mapping, diff)

history.switch_branch("main")
history.commit(merged_mapping, "Merge feature branch")
```

## Related Documentation

- `flyover_music_intelligence/controllers/models.py` - Data models
- `flyover_music_intelligence/controllers/MAPPING_EDITOR.md` - Visual editor
- `flyover_music_intelligence/controllers/TSI_FORMAT.md` - TSI format
- `Cursor Docs/workflows/controller-mapping-studio.md` - Workflow guide
- `Cursor Docs/architecture/music-intelligence-architecture.md` - System architecture
