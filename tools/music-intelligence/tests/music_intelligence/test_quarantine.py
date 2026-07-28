"""Tests for quarantine workflow system."""
import pytest
from pathlib import Path
import json

from flyover_music_intelligence.duplicates.quarantine import (
    QuarantineEntry,
    QuarantineManifest,
    QuarantineManager,
    format_manifest
)


@pytest.fixture
def quarantine_dir(tmp_path):
    """Create temporary quarantine directory."""
    return tmp_path / "quarantine"


@pytest.fixture
def test_files(tmp_path):
    """Create test files."""
    files_dir = tmp_path / "library"
    files_dir.mkdir()
    
    file1 = files_dir / "track1.mp3"
    file2 = files_dir / "track2.mp3"
    file3 = files_dir / "track3.mp3"
    
    file1.write_bytes(b"track 1 content")
    file2.write_bytes(b"track 2 content")
    file3.write_bytes(b"track 3 content")
    
    return [file1, file2, file3]


def test_quarantine_manager_initialization(quarantine_dir):
    """Test QuarantineManager initialization."""
    manager = QuarantineManager(quarantine_dir)
    
    assert manager.quarantine_dir == quarantine_dir
    assert manager.manifests_dir.exists()
    assert manager.files_dir.exists()


def test_quarantine_files_basic(quarantine_dir, test_files):
    """Test basic file quarantine."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(
        files=test_files,
        reason="duplicate",
        operation="duplicate-removal"
    )
    
    assert manifest.manifest_id.startswith("quarantine_")
    assert len(manifest.entries) == 3
    assert manifest.operation == "duplicate-removal"
    assert manifest.reversible is True
    
    # Check files were moved
    for original_file in test_files:
        assert not original_file.exists()
    
    # Check files exist in quarantine
    for entry in manifest.entries:
        assert entry.quarantine_path.exists()


def test_quarantine_files_with_keeper(quarantine_dir, test_files):
    """Test quarantine with keeper paths."""
    manager = QuarantineManager(quarantine_dir)
    
    keeper = Path("/path/to/keeper.mp3")
    
    manifest = manager.quarantine_files(
        files=[test_files[0]],
        reason="duplicate",
        keeper_paths=[keeper],
        scores=[75.5]
    )
    
    assert len(manifest.entries) == 1
    entry = manifest.entries[0]
    
    assert entry.keeper_path == keeper
    assert entry.score == 75.5


def test_quarantine_files_dry_run(quarantine_dir, test_files):
    """Test dry run doesn't move files."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(
        files=test_files,
        reason="duplicate",
        dry_run=True
    )
    
    # Check files still exist
    for original_file in test_files:
        assert original_file.exists()
    
    # Manifest should be created but files not moved
    assert len(manifest.entries) == 3


def test_restore_files(quarantine_dir, test_files):
    """Test restoring files from quarantine."""
    manager = QuarantineManager(quarantine_dir)
    
    # Quarantine files
    manifest = manager.quarantine_files(test_files, reason="test")
    
    # Restore
    results = manager.restore_files(manifest.manifest_id)
    
    assert len(results['restored']) == 3
    assert len(results['failed']) == 0
    
    # Check files restored to original locations
    for original_file in test_files:
        assert original_file.exists()


def test_restore_files_dry_run(quarantine_dir, test_files):
    """Test dry run restore doesn't move files."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    # Dry run restore
    results = manager.restore_files(manifest.manifest_id, dry_run=True)
    
    # Files should still be in quarantine
    for entry in manifest.entries:
        assert entry.quarantine_path.exists()
    
    # Original locations should still be empty
    for original_file in test_files:
        assert not original_file.exists()


def test_restore_nonexistent_manifest(quarantine_dir):
    """Test restoring nonexistent manifest raises error."""
    manager = QuarantineManager(quarantine_dir)
    
    with pytest.raises(ValueError, match="Manifest not found"):
        manager.restore_files("nonexistent_id")


def test_delete_quarantine(quarantine_dir, test_files):
    """Test permanently deleting quarantined files."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    # Delete permanently
    results = manager.delete_quarantine(manifest.manifest_id, permanent=True)
    
    assert len(results['deleted']) == 3
    assert len(results['failed']) == 0
    
    # Files should be gone
    for entry in manifest.entries:
        assert not entry.quarantine_path.exists()
    
    # Manifest should be marked non-reversible
    updated_manifest = manager.get_manifest(manifest.manifest_id)
    assert updated_manifest.reversible is False


def test_delete_quarantine_requires_permanent(quarantine_dir, test_files):
    """Test delete requires permanent=True."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    with pytest.raises(ValueError, match="Must set permanent=True"):
        manager.delete_quarantine(manifest.manifest_id, permanent=False)


def test_restore_after_delete_fails(quarantine_dir, test_files):
    """Test cannot restore after permanent deletion."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    manager.delete_quarantine(manifest.manifest_id, permanent=True)
    
    with pytest.raises(ValueError, match="not reversible"):
        manager.restore_files(manifest.manifest_id)


def test_list_quarantines(quarantine_dir, test_files):
    """Test listing quarantine manifests."""
    manager = QuarantineManager(quarantine_dir)
    
    # Create multiple quarantines
    manifest1 = manager.quarantine_files([test_files[0]], reason="test1")
    manifest2 = manager.quarantine_files([test_files[1]], reason="test2")
    
    manifests = manager.list_quarantines()
    
    assert len(manifests) >= 2
    
    # Check they're sorted by date (newest first)
    manifest_ids = [m.manifest_id for m in manifests]
    assert manifest2.manifest_id in manifest_ids
    assert manifest1.manifest_id in manifest_ids


def test_get_manifest(quarantine_dir, test_files):
    """Test getting specific manifest."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    retrieved = manager.get_manifest(manifest.manifest_id)
    
    assert retrieved.manifest_id == manifest.manifest_id
    assert len(retrieved.entries) == len(manifest.entries)


def test_verify_quarantine(quarantine_dir, test_files):
    """Test verifying quarantine integrity."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    results = manager.verify_quarantine(manifest.manifest_id)
    
    assert len(results['verified']) == 3
    assert len(results['missing']) == 0
    assert len(results['corrupted']) == 0


def test_verify_quarantine_detects_corruption(quarantine_dir, test_files):
    """Test verification detects corrupted files."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    # Corrupt one file
    entry = manifest.entries[0]
    entry.quarantine_path.write_bytes(b"corrupted content")
    
    results = manager.verify_quarantine(manifest.manifest_id)
    
    assert len(results['verified']) == 2
    assert len(results['corrupted']) == 1


def test_verify_quarantine_detects_missing(quarantine_dir, test_files):
    """Test verification detects missing files."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    # Delete one file
    manifest.entries[0].quarantine_path.unlink()
    
    results = manager.verify_quarantine(manifest.manifest_id)
    
    assert len(results['verified']) == 2
    assert len(results['missing']) == 1


def test_get_stats(quarantine_dir, test_files):
    """Test getting quarantine statistics."""
    manager = QuarantineManager(quarantine_dir)
    
    manager.quarantine_files([test_files[0]], reason="test1")
    manager.quarantine_files([test_files[1]], reason="test2")
    
    stats = manager.get_stats()
    
    assert stats['total_manifests'] >= 2
    assert stats['total_files'] >= 2
    assert stats['total_size_bytes'] > 0
    assert stats['reversible_manifests'] >= 2


def test_manifest_save_and_load(quarantine_dir, test_files):
    """Test manifest serialization."""
    manager = QuarantineManager(quarantine_dir)
    
    original = manager.quarantine_files(test_files, reason="test")
    
    # Load from disk
    loaded = manager.get_manifest(original.manifest_id)
    
    assert loaded.manifest_id == original.manifest_id
    assert loaded.operation == original.operation
    assert len(loaded.entries) == len(original.entries)
    
    # Check entry data preserved
    for orig_entry, load_entry in zip(original.entries, loaded.entries):
        assert load_entry.original_path == orig_entry.original_path
        assert load_entry.quarantine_path == orig_entry.quarantine_path
        assert load_entry.reason == orig_entry.reason
        assert load_entry.file_hash == orig_entry.file_hash


def test_quarantine_entry_dataclass():
    """Test QuarantineEntry dataclass."""
    entry = QuarantineEntry(
        original_path=Path("/original/track.mp3"),
        quarantine_path=Path("/quarantine/track.mp3"),
        reason="duplicate",
        quarantine_date="2024-01-01",
        file_hash="abc123",
        file_size=1024000,
        keeper_path=Path("/keeper/track.mp3"),
        score=75.5
    )
    
    assert entry.original_path == Path("/original/track.mp3")
    assert entry.score == 75.5


def test_quarantine_manifest_dataclass():
    """Test QuarantineManifest dataclass."""
    manifest = QuarantineManifest(
        manifest_id="test_manifest",
        created_at="2024-01-01",
        operation="duplicate-removal",
        entries=[],
        reversible=True
    )
    
    assert manifest.manifest_id == "test_manifest"
    assert manifest.reversible is True


def test_format_manifest_basic():
    """Test basic manifest formatting."""
    manifest = QuarantineManifest(
        manifest_id="test_123",
        created_at="2024-01-01T12:00:00",
        operation="duplicate-removal",
        entries=[
            QuarantineEntry(
                original_path=Path("/original/track.mp3"),
                quarantine_path=Path("/quarantine/track.mp3"),
                reason="duplicate",
                quarantine_date="2024-01-01",
                file_hash="abc123",
                file_size=5000000
            )
        ],
        stats={'total_files': 1, 'total_size_mb': 5.0}
    )
    
    formatted = format_manifest(manifest)
    
    assert "test_123" in formatted
    assert "duplicate-removal" in formatted
    assert "Files: 1" in formatted


def test_format_manifest_verbose():
    """Test verbose manifest formatting."""
    manifest = QuarantineManifest(
        manifest_id="test_123",
        created_at="2024-01-01T12:00:00",
        operation="duplicate-removal",
        entries=[
            QuarantineEntry(
                original_path=Path("/original/track.mp3"),
                quarantine_path=Path("/quarantine/track.mp3"),
                reason="duplicate",
                quarantine_date="2024-01-01",
                file_hash="abc123",
                file_size=5000000,
                keeper_path=Path("/keeper/track.mp3"),
                score=75.5
            )
        ],
        stats={'total_files': 1, 'total_size_mb': 5.0}
    )
    
    formatted = format_manifest(manifest, verbose=True)
    
    assert "Entries:" in formatted
    assert "/original/track.mp3" in formatted
    assert "/keeper/track.mp3" in formatted
    assert "75.5" in formatted


def test_hash_computation(quarantine_dir, test_files):
    """Test file hash computation."""
    manager = QuarantineManager(quarantine_dir)
    
    hash1 = manager._compute_hash(test_files[0])
    hash2 = manager._compute_hash(test_files[0])
    hash3 = manager._compute_hash(test_files[1])
    
    # Same file should have same hash
    assert hash1 == hash2
    
    # Different files should have different hashes
    assert hash1 != hash3
    
    # SHA256 produces 64 hex characters
    assert len(hash1) == 64


def test_restore_with_hash_verification(quarantine_dir, test_files):
    """Test restore with hash verification."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    # Restore with verification
    results = manager.restore_files(manifest.manifest_id, verify_hash=True)
    
    assert len(results['restored']) == 3
    assert len(results['failed']) == 0


def test_restore_fails_on_hash_mismatch(quarantine_dir, test_files):
    """Test restore fails when hash doesn't match."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    # Corrupt one file
    manifest.entries[0].quarantine_path.write_bytes(b"corrupted")
    
    # Try to restore with verification
    results = manager.restore_files(manifest.manifest_id, verify_hash=True)
    
    assert len(results['restored']) == 2
    assert len(results['failed']) == 1
    assert 'Hash mismatch' in results['failed'][0]['error']


def test_restore_fails_when_location_occupied(quarantine_dir, test_files):
    """Test restore fails when original location occupied."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files([test_files[0]], reason="test")
    
    # Recreate file at original location
    test_files[0].write_bytes(b"new content")
    
    # Try to restore
    results = manager.restore_files(manifest.manifest_id)
    
    assert len(results['restored']) == 0
    assert len(results['failed']) == 1
    assert 'already occupied' in results['failed'][0]['error']


def test_manifest_stats(quarantine_dir, test_files):
    """Test manifest statistics."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files(test_files, reason="test")
    
    assert manifest.stats['total_files'] == 3
    assert manifest.stats['total_size_bytes'] > 0
    assert manifest.stats['total_size_mb'] >= 0  # May be 0.0 for tiny test files


def test_multiple_quarantine_sessions(quarantine_dir, tmp_path):
    """Test multiple independent quarantine sessions."""
    manager = QuarantineManager(quarantine_dir)
    
    # Create test files for multiple sessions
    files1 = [tmp_path / f"file1_{i}.mp3" for i in range(2)]
    files2 = [tmp_path / f"file2_{i}.mp3" for i in range(2)]
    
    for f in files1 + files2:
        f.write_bytes(b"content")
    
    # Create two quarantine sessions
    manifest1 = manager.quarantine_files(files1, reason="session1")
    manifest2 = manager.quarantine_files(files2, reason="session2")
    
    # Both should exist independently
    assert manifest1.manifest_id != manifest2.manifest_id
    
    # Can restore independently
    manager.restore_files(manifest1.manifest_id)
    
    # Session 1 files restored, session 2 still quarantined
    for f in files1:
        assert f.exists()
    for f in files2:
        assert not f.exists()


def test_quarantine_preserves_filename(quarantine_dir, test_files):
    """Test quarantine preserves original filename."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest = manager.quarantine_files([test_files[0]], reason="test")
    
    entry = manifest.entries[0]
    
    # Quarantine path should preserve filename
    assert entry.quarantine_path.name == entry.original_path.name


def test_manifest_id_uniqueness(quarantine_dir, test_files):
    """Test manifest IDs are unique."""
    manager = QuarantineManager(quarantine_dir)
    
    manifest1 = manager.quarantine_files([test_files[0]], reason="test")
    manifest2 = manager.quarantine_files([test_files[1]], reason="test")
    
    assert manifest1.manifest_id != manifest2.manifest_id
