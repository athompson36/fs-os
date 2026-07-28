"""Tests for SQLite catalog implementation."""
import tempfile
from pathlib import Path

import pytest

from flyover_music_intelligence.library import Catalog, get_schema_version, SCHEMA_VERSION
from flyover_music_intelligence.models import TrackRecord, TempoPoint, LoopCandidate


def test_catalog_in_memory_initialization():
    """Test in-memory catalog creation."""
    catalog = Catalog()
    assert catalog.count() == 0
    catalog.close()


def test_catalog_file_initialization():
    """Test file-based catalog creation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_catalog.db"
        catalog = Catalog(db_path)
        
        assert db_path.exists()
        assert get_schema_version(catalog.conn) == SCHEMA_VERSION
        assert catalog.count() == 0
        
        catalog.close()


def test_add_simple_track():
    """Test adding a track with minimal data."""
    catalog = Catalog()
    
    record = TrackRecord(
        path=Path("/music/test.wav"),
        size=1024000,
        modified=1234567890.0,
        global_bpm=128.0,
        key="C major"
    )
    
    track_id = catalog.add(record)
    assert track_id > 0
    assert catalog.count() == 1
    
    catalog.close()


def test_add_track_with_tempo_map():
    """Test adding track with dynamic tempo map."""
    catalog = Catalog()
    
    record = TrackRecord(
        path=Path("/music/dynamic.wav"),
        size=2048000,
        modified=1234567890.0,
        global_bpm=120.0,
        tempo_map=[
            TempoPoint(0.0, 120.0, 1.0),
            TempoPoint(60.0, 123.0, 0.95),
            TempoPoint(120.0, 118.0, 0.98)
        ]
    )
    
    track_id = catalog.add(record)
    retrieved = catalog.get_by_path(Path("/music/dynamic.wav"))
    
    assert retrieved is not None
    assert len(retrieved.tempo_map) == 3
    assert retrieved.tempo_map[1].bpm == 123.0
    assert retrieved.tempo_map[1].time_sec == 60.0
    
    catalog.close()


def test_add_track_with_loop_candidates():
    """Test adding track with loop candidates."""
    catalog = Catalog()
    
    record = TrackRecord(
        path=Path("/music/loopy.wav"),
        size=3072000,
        modified=1234567890.0,
        global_bpm=130.0,
        loop_candidates=[
            LoopCandidate(30.0, 62.0, 16, 0.85, True, 4, "Good loop for drops"),
            LoopCandidate(90.0, 106.0, 8, 0.72, False)
        ]
    )
    
    catalog.add(record)
    retrieved = catalog.get_by_path(Path("/music/loopy.wav"))
    
    assert retrieved is not None
    assert len(retrieved.loop_candidates) == 2
    assert retrieved.loop_candidates[0].flag_for_review
    assert retrieved.loop_candidates[0].user_rating == 4
    assert retrieved.loop_candidates[1].score == 0.72
    
    catalog.close()


def test_add_track_with_vibe_tags():
    """Test adding track with vibe tags."""
    catalog = Catalog()
    
    record = TrackRecord(
        path=Path("/music/vibes.wav"),
        size=2560000,
        modified=1234567890.0,
        global_bpm=124.0,
        vibe=["house-compatible", "dark", "euphoric"]
    )
    
    catalog.add(record)
    retrieved = catalog.get_by_path(Path("/music/vibes.wav"))
    
    assert retrieved is not None
    assert set(retrieved.vibe) == {"house-compatible", "dark", "euphoric"}
    
    catalog.close()


def test_get_by_path():
    """Test retrieving track by path."""
    catalog = Catalog()
    
    record1 = TrackRecord(path=Path("/music/track1.wav"), size=1000, modified=1000.0)
    record2 = TrackRecord(path=Path("/music/track2.wav"), size=2000, modified=2000.0)
    
    catalog.add(record1)
    catalog.add(record2)
    
    retrieved = catalog.get_by_path(Path("/music/track1.wav"))
    assert retrieved is not None
    assert retrieved.size == 1000
    
    not_found = catalog.get_by_path(Path("/music/nonexistent.wav"))
    assert not_found is None
    
    catalog.close()


def test_get_by_hash():
    """Test retrieving track by SHA-256 hash."""
    catalog = Catalog()
    
    record = TrackRecord(
        path=Path("/music/hashed.wav"),
        size=1500000,
        modified=1500000.0,
        sha256="abc123def456"
    )
    
    catalog.add(record)
    
    retrieved = catalog.get_by_hash("abc123def456")
    assert retrieved is not None
    assert retrieved.path == Path("/music/hashed.wav")
    
    not_found = catalog.get_by_hash("nonexistent")
    assert not_found is None
    
    catalog.close()


def test_search_by_bpm():
    """Test searching by BPM range."""
    catalog = Catalog()
    
    catalog.add(TrackRecord(path=Path("/music/slow.wav"), size=1000, modified=1000.0, global_bpm=100.0))
    catalog.add(TrackRecord(path=Path("/music/medium.wav"), size=1000, modified=1000.0, global_bpm=125.0))
    catalog.add(TrackRecord(path=Path("/music/fast.wav"), size=1000, modified=1000.0, global_bpm=140.0))
    
    results = catalog.search(bpm_min=120.0, bpm_max=130.0)
    assert len(results) == 1
    assert results[0].path == Path("/music/medium.wav")
    
    catalog.close()


def test_search_by_key():
    """Test searching by musical key."""
    catalog = Catalog()
    
    catalog.add(TrackRecord(path=Path("/music/c_major.wav"), size=1000, modified=1000.0, key="C major"))
    catalog.add(TrackRecord(path=Path("/music/c_minor.wav"), size=1000, modified=1000.0, key="C minor"))
    catalog.add(TrackRecord(path=Path("/music/d_major.wav"), size=1000, modified=1000.0, key="D major"))
    
    results = catalog.search(key="C")
    assert len(results) == 2
    
    results = catalog.search(key="C major")
    assert len(results) == 1
    assert results[0].path == Path("/music/c_major.wav")
    
    catalog.close()


def test_search_by_vibe():
    """Test searching by vibe tags."""
    catalog = Catalog()
    
    catalog.add(TrackRecord(
        path=Path("/music/house1.wav"),
        size=1000,
        modified=1000.0,
        vibe=["house-compatible", "euphoric"]
    ))
    catalog.add(TrackRecord(
        path=Path("/music/house2.wav"),
        size=1000,
        modified=1000.0,
        vibe=["house-compatible", "dark"]
    ))
    catalog.add(TrackRecord(
        path=Path("/music/techno.wav"),
        size=1000,
        modified=1000.0,
        vibe=["techno", "minimal"]
    ))
    
    results = catalog.search(vibe=["house-compatible"])
    assert len(results) == 2
    
    results = catalog.search(vibe=["euphoric"])
    assert len(results) == 1
    assert results[0].path == Path("/music/house1.wav")
    
    catalog.close()


def test_search_combined_criteria():
    """Test searching with multiple criteria."""
    catalog = Catalog()
    
    catalog.add(TrackRecord(
        path=Path("/music/perfect.wav"),
        size=1000,
        modified=1000.0,
        global_bpm=128.0,
        key="A minor",
        vibe=["house-compatible"]
    ))
    catalog.add(TrackRecord(
        path=Path("/music/wrong_bpm.wav"),
        size=1000,
        modified=1000.0,
        global_bpm=140.0,
        key="A minor",
        vibe=["house-compatible"]
    ))
    catalog.add(TrackRecord(
        path=Path("/music/wrong_key.wav"),
        size=1000,
        modified=1000.0,
        global_bpm=128.0,
        key="C major",
        vibe=["house-compatible"]
    ))
    
    results = catalog.search(
        bpm_min=120.0,
        bpm_max=135.0,
        key="A",
        vibe=["house-compatible"]
    )
    
    assert len(results) == 1
    assert results[0].path == Path("/music/perfect.wav")
    
    catalog.close()


def test_update_track():
    """Test updating an existing track."""
    catalog = Catalog()
    
    # Add original
    record = TrackRecord(
        path=Path("/music/track.wav"),
        size=1000,
        modified=1000.0,
        global_bpm=120.0
    )
    catalog.add(record)
    
    # Update with new data
    updated = TrackRecord(
        path=Path("/music/track.wav"),
        size=1000,
        modified=2000.0,
        global_bpm=125.0,
        key="C major"
    )
    catalog.update(updated)
    
    # Verify update
    retrieved = catalog.get_by_path(Path("/music/track.wav"))
    assert retrieved.global_bpm == 125.0
    assert retrieved.key == "C major"
    assert catalog.count() == 1  # Should still be 1 track
    
    catalog.close()


def test_delete_track():
    """Test deleting a track."""
    catalog = Catalog()
    
    record = TrackRecord(path=Path("/music/delete_me.wav"), size=1000, modified=1000.0)
    catalog.add(record)
    
    assert catalog.count() == 1
    
    deleted = catalog.delete(Path("/music/delete_me.wav"))
    assert deleted
    assert catalog.count() == 0
    
    # Try deleting non-existent track
    not_deleted = catalog.delete(Path("/music/nonexistent.wav"))
    assert not not_deleted
    
    catalog.close()


def test_needs_analysis():
    """Test incremental analysis check."""
    catalog = Catalog()
    
    # Add track with modified time 1000
    record = TrackRecord(
        path=Path("/music/track.wav"),
        size=1000,
        modified=1000.0
    )
    catalog.add(record)
    
    # File hasn't changed (same modified time)
    assert not catalog.needs_analysis(Path("/music/track.wav"), 1000.0)
    
    # File hasn't changed (older modified time)
    assert not catalog.needs_analysis(Path("/music/track.wav"), 999.0)
    
    # File has been modified (newer modified time)
    assert catalog.needs_analysis(Path("/music/track.wav"), 2000.0)
    
    # New file (not in catalog)
    assert catalog.needs_analysis(Path("/music/new_file.wav"), 1500.0)
    
    catalog.close()


def test_context_manager():
    """Test using catalog as context manager."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_catalog.db"
        
        with Catalog(db_path) as catalog:
            record = TrackRecord(path=Path("/music/test.wav"), size=1000, modified=1000.0)
            catalog.add(record)
            assert catalog.count() == 1
        
        # Reopen and verify data persisted
        with Catalog(db_path) as catalog:
            assert catalog.count() == 1
            retrieved = catalog.get_by_path(Path("/music/test.wav"))
            assert retrieved is not None
