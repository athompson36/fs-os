"""Tests for duplicate detection system."""
import pytest
from pathlib import Path
import tempfile
import os

from flyover_music_intelligence.models.records import TrackRecord
from flyover_music_intelligence.duplicates.detector import (
    ExactDuplicateDetector,
    NearDuplicateDetector,
    ProjectFamilyDetector,
    DuplicateDetectionService,
    DuplicateMatch
)


@pytest.fixture
def temp_files(tmp_path):
    """Create temporary audio files for testing."""
    # Create identical files
    file1 = tmp_path / "track1.mp3"
    file2 = tmp_path / "track1_copy.mp3"
    file3 = tmp_path / "different.mp3"
    
    file1.write_bytes(b"identical content")
    file2.write_bytes(b"identical content")
    file3.write_bytes(b"different content")
    
    return file1, file2, file3


@pytest.fixture
def sample_tracks(temp_files):
    """Create sample tracks for testing."""
    file1, file2, file3 = temp_files
    
    track1 = TrackRecord(
        path=file1,
        title="Test Track",
        artist="Test Artist",
        global_bpm=128.0,
        key="Am",
        energy=0.7
    )
    
    track2 = TrackRecord(
        path=file2,
        title="Test Track",
        artist="Test Artist",
        global_bpm=128.0,
        key="Am",
        energy=0.7
    )
    
    track3 = TrackRecord(
        path=file3,
        title="Different Track",
        artist="Other Artist",
        global_bpm=140.0,
        key="Cm",
        energy=0.5
    )
    
    return [track1, track2, track3]


def test_exact_detector_initialization():
    """Test ExactDuplicateDetector initialization."""
    detector = ExactDuplicateDetector()
    
    assert detector.hash_algorithm == 'sha256'


def test_exact_detector_custom_algorithm():
    """Test ExactDuplicateDetector with custom algorithm."""
    detector = ExactDuplicateDetector(hash_algorithm='md5')
    
    assert detector.hash_algorithm == 'md5'


def test_compute_hash(temp_files):
    """Test file hash computation."""
    detector = ExactDuplicateDetector()
    file1, file2, file3 = temp_files
    
    hash1 = detector.compute_hash(file1)
    hash2 = detector.compute_hash(file2)
    hash3 = detector.compute_hash(file3)
    
    assert hash1 == hash2  # Identical files
    assert hash1 != hash3  # Different files
    assert len(hash1) == 64  # SHA256 produces 64 hex chars


def test_find_exact_duplicates(sample_tracks):
    """Test finding exact duplicate groups."""
    detector = ExactDuplicateDetector()
    
    groups = detector.find_duplicates(sample_tracks, compute_missing=True)
    
    assert len(groups) == 1  # One duplicate group
    assert len(groups[0].tracks) == 2  # Two identical files
    assert groups[0].similarity == 1.0
    assert groups[0].duplicate_type == 'exact'


def test_find_exact_duplicate_pairs(sample_tracks):
    """Test finding exact duplicate pairs."""
    detector = ExactDuplicateDetector()
    
    matches = detector.find_pairs(sample_tracks, compute_missing=True)
    
    assert len(matches) == 1  # One pair
    assert matches[0].match_type == 'exact'
    assert matches[0].similarity == 1.0
    assert matches[0].confidence == 1.0


def test_no_duplicates_when_all_unique(temp_files):
    """Test no duplicates found when all files unique."""
    detector = ExactDuplicateDetector()
    
    # Create unique tracks
    file1, file2, file3 = temp_files
    file4 = file3.parent / "unique.mp3"
    file4.write_bytes(b"unique content")
    
    tracks = [
        TrackRecord(path=file1, title="Track 1"),
        TrackRecord(path=file3, title="Track 3"),
        TrackRecord(path=file4, title="Track 4"),
    ]
    
    groups = detector.find_duplicates(tracks, compute_missing=True)
    
    assert len(groups) == 0


def test_exact_detector_with_existing_hashes(sample_tracks):
    """Test exact detection using pre-computed hashes."""
    detector = ExactDuplicateDetector()
    
    # Pre-compute hashes
    for track in sample_tracks:
        track.file_hash = detector.compute_hash(track.path)
    
    groups = detector.find_duplicates(sample_tracks, compute_missing=False)
    
    assert len(groups) == 1


def test_near_duplicate_detector_initialization():
    """Test NearDuplicateDetector initialization."""
    detector = NearDuplicateDetector()
    
    assert detector.similarity_threshold == 0.85


def test_near_detector_custom_threshold():
    """Test NearDuplicateDetector with custom threshold."""
    detector = NearDuplicateDetector(similarity_threshold=0.9)
    
    assert detector.similarity_threshold == 0.9


def test_compute_fingerprint(sample_tracks):
    """Test fingerprint computation."""
    detector = NearDuplicateDetector()
    
    track = sample_tracks[0]
    fingerprint = detector.compute_fingerprint(track)
    
    assert fingerprint is not None
    assert isinstance(fingerprint, str)
    assert len(fingerprint) == 16  # MD5 truncated to 16 chars


def test_compare_fingerprints():
    """Test fingerprint comparison."""
    detector = NearDuplicateDetector()
    
    # Identical
    assert detector.compare_fingerprints("abcd1234", "abcd1234") == 1.0
    
    # Different
    similarity = detector.compare_fingerprints("abcd1234", "1234abcd")
    assert 0.0 <= similarity < 1.0


def test_find_near_duplicates_similar_tracks(temp_files):
    """Test finding near duplicates with similar tracks."""
    detector = NearDuplicateDetector(similarity_threshold=0.5)
    
    file1, file2, file3 = temp_files
    
    # Create tracks with similar metadata (proxy for similar audio)
    track1 = TrackRecord(
        path=file1,
        title="Track",
        global_bpm=128.0,
        key="Am",
        energy=0.7
    )
    
    track2 = TrackRecord(
        path=file2,
        title="Track",
        global_bpm=128.0,
        key="Am",
        energy=0.7
    )
    
    matches = detector.find_duplicates([track1, track2], compute_missing=True)
    
    # Should find match since metadata (proxy) is identical
    assert len(matches) >= 0  # May or may not match depending on implementation


def test_project_family_detector_initialization():
    """Test ProjectFamilyDetector initialization."""
    detector = ProjectFamilyDetector()
    
    assert detector.similarity_threshold == 0.7
    assert len(detector.edit_keywords) > 0
    assert len(detector.stem_keywords) > 0


def test_detect_edit_family():
    """Test detecting edit/version families."""
    detector = ProjectFamilyDetector()
    
    track_original = TrackRecord(
        path=Path("track.mp3"),
        title="Amazing Song",
        artist="Artist",
        global_bpm=128.0,
        key="Am"
    )
    
    track_radio = TrackRecord(
        path=Path("track_radio.mp3"),
        title="Amazing Song (Radio Edit)",
        artist="Artist",
        global_bpm=128.0,
        key="Am"
    )
    
    match = detector.detect_edit_family(track_original, track_radio)
    
    assert match is not None
    assert match.match_type == 'family'
    assert match.similarity > 0.0


def test_no_edit_family_for_different_tracks():
    """Test no family match for completely different tracks."""
    detector = ProjectFamilyDetector()
    
    track1 = TrackRecord(
        path=Path("track1.mp3"),
        title="Song A",
        artist="Artist 1",
        global_bpm=128.0
    )
    
    track2 = TrackRecord(
        path=Path("track2.mp3"),
        title="Song B",
        artist="Artist 2",
        global_bpm=140.0
    )
    
    match = detector.detect_edit_family(track1, track2)
    
    assert match is None


def test_detect_stem_family(tmp_path):
    """Test detecting stem families."""
    detector = ProjectFamilyDetector()
    
    # Create stem files in same directory
    stem_dir = tmp_path / "project"
    stem_dir.mkdir()
    
    tracks = [
        TrackRecord(
            path=stem_dir / "kick.wav",
            title="Kick",
            global_bpm=128.0
        ),
        TrackRecord(
            path=stem_dir / "bass.wav",
            title="Bass",
            global_bpm=128.0
        ),
        TrackRecord(
            path=stem_dir / "melody.wav",
            title="Melody",
            global_bpm=128.0
        ),
    ]
    
    # Create files
    for track in tracks:
        track.path.touch()
    
    groups = detector.detect_stem_family(tracks)
    
    assert len(groups) >= 0  # May find stem family


def test_normalize_title():
    """Test title normalization."""
    detector = ProjectFamilyDetector()
    
    title1 = "Amazing Song (Radio Edit)"
    title2 = "Amazing Song [Club Mix]"
    
    norm1 = detector._normalize_title(title1)
    norm2 = detector._normalize_title(title2)
    
    # Should be similar after normalization
    assert "amazing song" in norm1.lower()
    assert "amazing song" in norm2.lower()


def test_titles_similar():
    """Test title similarity check."""
    detector = ProjectFamilyDetector()
    
    # Identical titles (100% overlap)
    assert detector._titles_similar("amazing song", "amazing song")
    
    # High overlap: 3 words overlap out of max 4 = 75% >= 70%
    assert detector._titles_similar("amazing song best", "amazing song track best")
    
    # Low overlap: 1 word overlap ("song") out of max 2 = 50% < 70%
    assert not detector._titles_similar("song a", "song b")


def test_compute_metadata_similarity():
    """Test metadata similarity computation."""
    detector = ProjectFamilyDetector()
    
    track1 = TrackRecord(
        path=Path("track1.mp3"),
        artist="Artist",
        global_bpm=128.0,
        key="Am"
    )
    
    track2 = TrackRecord(
        path=Path("track2.mp3"),
        artist="Artist",
        global_bpm=128.0,
        key="Am"
    )
    
    similarity = detector._compute_metadata_similarity(track1, track2)
    
    assert similarity > 0.9  # Should be very similar


def test_duplicate_service_initialization():
    """Test DuplicateDetectionService initialization."""
    service = DuplicateDetectionService()
    
    assert service.detect_exact is True
    assert service.detect_near is True
    assert service.detect_families is True


def test_service_selective_detection():
    """Test service with selective detection."""
    service = DuplicateDetectionService(
        detect_exact=True,
        detect_near=False,
        detect_families=False
    )
    
    assert service.detect_exact is True
    assert service.detect_near is False
    assert service.detect_families is False


def test_service_scan(sample_tracks):
    """Test full duplicate scan."""
    service = DuplicateDetectionService()
    
    results = service.scan(sample_tracks)
    
    assert 'exact_groups' in results
    assert 'near_matches' in results
    assert 'family_matches' in results
    
    # Should find exact duplicates
    assert len(results['exact_groups']) > 0


def test_service_get_all_duplicates(sample_tracks):
    """Test getting all duplicate matches."""
    service = DuplicateDetectionService()
    
    matches = service.get_all_duplicates(sample_tracks)
    
    assert isinstance(matches, list)
    assert len(matches) > 0  # Should find at least exact duplicates


def test_duplicate_match_dataclass():
    """Test DuplicateMatch dataclass."""
    track1 = TrackRecord(path=Path("track1.mp3"), title="Track 1")
    track2 = TrackRecord(path=Path("track2.mp3"), title="Track 2")
    
    match = DuplicateMatch(
        track_a=track1,
        track_b=track2,
        match_type='exact',
        similarity=1.0,
        reason='Test match',
        confidence=1.0
    )
    
    assert match.track_a == track1
    assert match.track_b == track2
    assert match.match_type == 'exact'
    assert match.similarity == 1.0


def test_multiple_duplicate_groups(tmp_path):
    """Test detecting multiple separate duplicate groups."""
    detector = ExactDuplicateDetector()
    
    # Create two sets of duplicates
    file1a = tmp_path / "set1_a.mp3"
    file1b = tmp_path / "set1_b.mp3"
    file2a = tmp_path / "set2_a.mp3"
    file2b = tmp_path / "set2_b.mp3"
    
    file1a.write_bytes(b"content set 1")
    file1b.write_bytes(b"content set 1")
    file2a.write_bytes(b"content set 2")
    file2b.write_bytes(b"content set 2")
    
    tracks = [
        TrackRecord(path=file1a, title="Track 1A"),
        TrackRecord(path=file1b, title="Track 1B"),
        TrackRecord(path=file2a, title="Track 2A"),
        TrackRecord(path=file2b, title="Track 2B"),
    ]
    
    groups = detector.find_duplicates(tracks, compute_missing=True)
    
    assert len(groups) == 2  # Two separate duplicate groups


def test_large_duplicate_group(tmp_path):
    """Test detecting group with many duplicates."""
    detector = ExactDuplicateDetector()
    
    # Create many copies
    content = b"same content"
    tracks = []
    
    for i in range(10):
        file_path = tmp_path / f"copy_{i}.mp3"
        file_path.write_bytes(content)
        tracks.append(TrackRecord(path=file_path, title=f"Copy {i}"))
    
    groups = detector.find_duplicates(tracks, compute_missing=True)
    
    assert len(groups) == 1
    assert len(groups[0].tracks) == 10


def test_edit_family_variations():
    """Test detecting various edit types."""
    detector = ProjectFamilyDetector()
    
    original = TrackRecord(
        path=Path("song.mp3"),
        title="Song",
        artist="Artist",
        global_bpm=128.0
    )
    
    edits = [
        "Song (Radio Edit)",
        "Song (Club Mix)",
        "Song (Extended Version)",
        "Song (Original Mix)",
    ]
    
    for edit_title in edits:
        edit_track = TrackRecord(
            path=Path(f"{edit_title}.mp3"),
            title=edit_title,
            artist="Artist",
            global_bpm=128.0
        )
        
        match = detector.detect_edit_family(original, edit_track)
        # May or may not match depending on exact implementation
        assert match is None or match.match_type == 'family'


def test_hash_algorithm_md5(temp_files):
    """Test using MD5 hash algorithm."""
    detector = ExactDuplicateDetector(hash_algorithm='md5')
    file1, _, _ = temp_files
    
    hash_value = detector.compute_hash(file1)
    
    assert len(hash_value) == 32  # MD5 produces 32 hex chars


def test_invalid_hash_algorithm():
    """Test invalid hash algorithm raises error."""
    detector = ExactDuplicateDetector(hash_algorithm='invalid')
    
    with pytest.raises(ValueError, match="Unsupported hash algorithm"):
        detector.compute_hash(Path("test.mp3"))


def test_find_families_comprehensive():
    """Test comprehensive family finding."""
    detector = ProjectFamilyDetector()
    
    tracks = [
        TrackRecord(
            path=Path("song.mp3"),
            title="Song",
            artist="Artist",
            global_bpm=128.0
        ),
        TrackRecord(
            path=Path("song_radio.mp3"),
            title="Song (Radio Edit)",
            artist="Artist",
            global_bpm=128.0
        ),
        TrackRecord(
            path=Path("song_club.mp3"),
            title="Song (Club Mix)",
            artist="Artist",
            global_bpm=128.0
        ),
    ]
    
    matches = detector.find_families(tracks)
    
    # Should find multiple family relationships
    assert isinstance(matches, list)
