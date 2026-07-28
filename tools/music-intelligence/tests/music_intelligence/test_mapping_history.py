"""Tests for mapping history and rollback system."""
import pytest
from pathlib import Path
import time

from flyover_music_intelligence.controllers.models import ControllerMap, ControlBinding
from flyover_music_intelligence.controllers.history import (
    MappingHistory, MappingVersion, MappingDiff,
    format_diff, format_log
)


@pytest.fixture
def history_dir(tmp_path):
    """Create temporary history directory."""
    return tmp_path / "history"


@pytest.fixture
def sample_mapping():
    """Create sample controller mapping."""
    mapping = ControllerMap(
        name="Test Mapping",
        controller="S2 MK1",
        version="1.0.0"
    )
    
    binding = ControlBinding(
        control="deck-a-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    )
    mapping.add_binding(binding)
    
    return mapping


def test_mapping_history_initialization(history_dir):
    """Test MappingHistory initialization."""
    history = MappingHistory(history_dir)
    
    assert history.history_dir.exists()
    assert history.versions_dir.exists()
    assert history.index_file.exists()
    assert history.current_branch == "main"


def test_commit_creates_version(history_dir, sample_mapping):
    """Test committing creates a version."""
    history = MappingHistory(history_dir)
    
    version_id = history.commit(sample_mapping, "Initial commit", author="test")
    
    assert version_id is not None
    assert len(version_id) == 12  # SHA256 truncated to 12 chars
    assert version_id in history.index['versions']


def test_commit_updates_branch(history_dir, sample_mapping):
    """Test commit updates current branch."""
    history = MappingHistory(history_dir)
    
    version_id = history.commit(sample_mapping, "Test commit")
    
    assert history.index['branches']['main'] == version_id


def test_checkout_loads_mapping(history_dir, sample_mapping):
    """Test checking out a version."""
    history = MappingHistory(history_dir)
    
    version_id = history.commit(sample_mapping, "Test commit")
    loaded_mapping = history.checkout(version_id)
    
    assert loaded_mapping.name == sample_mapping.name
    assert loaded_mapping.controller == sample_mapping.controller
    assert len(loaded_mapping.bindings) == len(sample_mapping.bindings)


def test_checkout_nonexistent_version(history_dir):
    """Test checking out non-existent version raises error."""
    history = MappingHistory(history_dir)
    
    with pytest.raises(ValueError, match="not found"):
        history.checkout("nonexistent")


def test_multiple_commits(history_dir, sample_mapping):
    """Test creating multiple commits."""
    history = MappingHistory(history_dir)
    
    version1 = history.commit(sample_mapping, "First commit")
    
    # Modify mapping
    sample_mapping.add_binding(ControlBinding(
        control="deck-b-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    ))
    
    version2 = history.commit(sample_mapping, "Second commit")
    
    assert version1 != version2
    assert len(history.index['versions']) == 2


def test_rollback_one_step(history_dir, sample_mapping):
    """Test rolling back one version."""
    history = MappingHistory(history_dir)
    
    version1 = history.commit(sample_mapping, "Version 1")
    
    sample_mapping.add_binding(ControlBinding(
        control="deck-b-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    ))
    
    history.commit(sample_mapping, "Version 2")
    
    # Rollback
    rolled_back = history.rollback(steps=1)
    
    assert len(rolled_back.bindings) == 1  # Back to original


def test_rollback_multiple_steps(history_dir, sample_mapping):
    """Test rolling back multiple versions."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "Version 1")
    
    sample_mapping.add_binding(ControlBinding(
        control="deck-b-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    ))
    history.commit(sample_mapping, "Version 2")
    
    sample_mapping.add_binding(ControlBinding(
        control="crossfader",
        gesture="slide",
        command="Crossfader",
        interaction="direct"
    ))
    history.commit(sample_mapping, "Version 3")
    
    # Rollback 2 steps
    rolled_back = history.rollback(steps=2)
    
    assert len(rolled_back.bindings) == 1


def test_rollback_too_many_steps(history_dir, sample_mapping):
    """Test rolling back more steps than available."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "Only commit")
    
    with pytest.raises(ValueError, match="Cannot rollback"):
        history.rollback(steps=2)


def test_diff_added_bindings(history_dir, sample_mapping):
    """Test diff detects added bindings."""
    history = MappingHistory(history_dir)
    
    version1 = history.commit(sample_mapping, "Version 1")
    
    sample_mapping.add_binding(ControlBinding(
        control="deck-b-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    ))
    
    version2 = history.commit(sample_mapping, "Version 2")
    
    diff = history.diff(version1, version2)
    
    assert len(diff.added_bindings) == 1
    assert diff.added_bindings[0]['control'] == 'deck-b-sync'


def test_diff_removed_bindings(history_dir, sample_mapping):
    """Test diff detects removed bindings."""
    history = MappingHistory(history_dir)
    
    sample_mapping.add_binding(ControlBinding(
        control="deck-b-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    ))
    
    version1 = history.commit(sample_mapping, "Version 1")
    
    # Remove binding
    sample_mapping.bindings = sample_mapping.bindings[:1]
    
    version2 = history.commit(sample_mapping, "Version 2")
    
    diff = history.diff(version1, version2)
    
    assert len(diff.removed_bindings) == 1
    assert diff.removed_bindings[0]['control'] == 'deck-b-sync'


def test_diff_modified_bindings(history_dir, sample_mapping):
    """Test diff detects modified bindings."""
    history = MappingHistory(history_dir)
    
    version1 = history.commit(sample_mapping, "Version 1")
    
    # Modify command
    sample_mapping.bindings[0].command = "Master Sync"
    
    version2 = history.commit(sample_mapping, "Version 2")
    
    diff = history.diff(version1, version2)
    
    assert len(diff.modified_bindings) == 1
    old, new = diff.modified_bindings[0]
    assert old['command'] == 'Sync'
    assert new['command'] == 'Master Sync'


def test_diff_metadata_changes(history_dir, sample_mapping):
    """Test diff detects metadata changes."""
    history = MappingHistory(history_dir)
    
    version1 = history.commit(sample_mapping, "Version 1")
    
    sample_mapping.name = "Updated Mapping"
    sample_mapping.version = "2.0.0"
    
    version2 = history.commit(sample_mapping, "Version 2")
    
    diff = history.diff(version1, version2)
    
    assert 'name' in diff.metadata_changes
    assert diff.metadata_changes['name']['old'] == 'Test Mapping'
    assert diff.metadata_changes['name']['new'] == 'Updated Mapping'


def test_log_returns_history(history_dir, sample_mapping):
    """Test log returns commit history."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "First commit", author="alice")
    time.sleep(0.01)  # Ensure different timestamps
    history.commit(sample_mapping, "Second commit", author="bob")
    time.sleep(0.01)
    history.commit(sample_mapping, "Third commit", author="charlie")
    
    log = history.log(limit=10)
    
    assert len(log) == 3
    assert log[0].message == "Third commit"  # Newest first
    assert log[1].message == "Second commit"
    assert log[2].message == "First commit"


def test_log_respects_limit(history_dir, sample_mapping):
    """Test log respects limit parameter."""
    history = MappingHistory(history_dir)
    
    for i in range(5):
        history.commit(sample_mapping, f"Commit {i}")
        time.sleep(0.01)
    
    log = history.log(limit=3)
    
    assert len(log) == 3


def test_create_branch(history_dir, sample_mapping):
    """Test creating a new branch."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "Main commit")
    history.create_branch("experimental")
    
    assert "experimental" in history.index['branches']


def test_create_duplicate_branch(history_dir, sample_mapping):
    """Test creating duplicate branch raises error."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "Main commit")
    history.create_branch("feature")
    
    with pytest.raises(ValueError, match="already exists"):
        history.create_branch("feature")


def test_switch_branch(history_dir, sample_mapping):
    """Test switching branches."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "Main commit")
    history.create_branch("feature")
    history.switch_branch("feature")
    
    assert history.current_branch == "feature"


def test_switch_nonexistent_branch(history_dir):
    """Test switching to non-existent branch raises error."""
    history = MappingHistory(history_dir)
    
    with pytest.raises(ValueError, match="does not exist"):
        history.switch_branch("nonexistent")


def test_branch_isolation(history_dir, sample_mapping):
    """Test commits on different branches are isolated."""
    history = MappingHistory(history_dir)
    
    version_main = history.commit(sample_mapping, "Main commit")
    
    history.create_branch("feature")
    history.switch_branch("feature")
    
    sample_mapping.add_binding(ControlBinding(
        control="deck-b-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    ))
    
    version_feature = history.commit(sample_mapping, "Feature commit")
    
    assert version_main != version_feature
    assert history.index['branches']['main'] == version_main
    assert history.index['branches']['feature'] == version_feature


def test_list_branches(history_dir, sample_mapping):
    """Test listing all branches."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "Main commit")
    history.create_branch("feature1")
    history.create_branch("feature2")
    
    branches = history.list_branches()
    
    assert "main" in branches
    assert "feature1" in branches
    assert "feature2" in branches


def test_tag_version(history_dir, sample_mapping):
    """Test tagging a version."""
    history = MappingHistory(history_dir)
    
    version_id = history.commit(sample_mapping, "Release commit")
    history.tag(version_id, "v1.0")
    
    assert "v1.0" in history.index['tags']
    assert history.index['tags']['v1.0'] == version_id


def test_tag_duplicate(history_dir, sample_mapping):
    """Test creating duplicate tag raises error."""
    history = MappingHistory(history_dir)
    
    version_id = history.commit(sample_mapping, "Commit")
    history.tag(version_id, "stable")
    
    with pytest.raises(ValueError, match="already exists"):
        history.tag(version_id, "stable")


def test_get_tag(history_dir, sample_mapping):
    """Test retrieving version by tag."""
    history = MappingHistory(history_dir)
    
    version_id = history.commit(sample_mapping, "Tagged commit")
    history.tag(version_id, "v1.0")
    
    retrieved_id = history.get_tag("v1.0")
    
    assert retrieved_id == version_id


def test_get_nonexistent_tag(history_dir):
    """Test getting non-existent tag raises error."""
    history = MappingHistory(history_dir)
    
    with pytest.raises(ValueError, match="not found"):
        history.get_tag("nonexistent")


def test_export_backup(history_dir, sample_mapping, tmp_path):
    """Test exporting history backup."""
    history = MappingHistory(history_dir)
    
    history.commit(sample_mapping, "Commit 1")
    history.commit(sample_mapping, "Commit 2")
    
    backup_dir = tmp_path / "backups"
    archive_path = history.export_backup(backup_dir)
    
    assert archive_path.exists()
    assert archive_path.suffix == ".gz"
    assert "mapping_history" in archive_path.name


def test_format_diff():
    """Test formatting diff as text."""
    diff = MappingDiff(
        added_bindings=[
            {'control': 'deck-a-play', 'gesture': 'press', 'command': 'Play/Pause'}
        ],
        removed_bindings=[
            {'control': 'deck-a-cue', 'gesture': 'press', 'command': 'Cue'}
        ],
        modified_bindings=[
            (
                {'control': 'deck-a-sync', 'gesture': 'press', 'command': 'Sync'},
                {'control': 'deck-a-sync', 'gesture': 'press', 'command': 'Master Sync'}
            )
        ],
        metadata_changes={
            'version': {'old': '1.0.0', 'new': '2.0.0'}
        }
    )
    
    formatted = format_diff(diff)
    
    assert "Metadata Changes" in formatted
    assert "Added Bindings" in formatted
    assert "Removed Bindings" in formatted
    assert "Modified Bindings" in formatted


def test_format_log():
    """Test formatting version log as text."""
    versions = [
        MappingVersion(
            version_id="abc123",
            timestamp=1722200000.0,
            message="Test commit",
            author="testuser",
            mapping_data={},
            branch="main"
        )
    ]
    
    formatted = format_log(versions)
    
    assert "commit abc123" in formatted
    assert "Branch: main" in formatted
    assert "Author: testuser" in formatted
    assert "Test commit" in formatted


def test_version_parent_linkage(history_dir, sample_mapping):
    """Test versions link to their parents."""
    history = MappingHistory(history_dir)
    
    version1 = history.commit(sample_mapping, "First")
    version2 = history.commit(sample_mapping, "Second")
    version3 = history.commit(sample_mapping, "Third")
    
    ver3 = history._load_version(version3)
    ver2 = history._load_version(version2)
    ver1 = history._load_version(version1)
    
    assert ver3.parent_id == version2
    assert ver2.parent_id == version1
    assert ver1.parent_id is None


def test_history_persistence(history_dir, sample_mapping):
    """Test history persists across instances."""
    history1 = MappingHistory(history_dir)
    version_id = history1.commit(sample_mapping, "Test commit")
    
    # Create new instance with same directory
    history2 = MappingHistory(history_dir)
    
    assert version_id in history2.index['versions']
    loaded = history2.checkout(version_id)
    assert loaded.name == sample_mapping.name


def test_empty_history_rollback(history_dir):
    """Test rollback on empty history raises error."""
    history = MappingHistory(history_dir)
    
    with pytest.raises(ValueError, match="No versions"):
        history.rollback()


def test_log_on_empty_branch(history_dir):
    """Test log on empty branch returns empty list."""
    history = MappingHistory(history_dir)
    
    log = history.log()
    
    assert log == []
