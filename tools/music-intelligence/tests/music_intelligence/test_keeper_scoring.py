"""Tests for keeper scoring system."""
import pytest
from pathlib import Path
import tempfile
import time

from flyover_music_intelligence.models.records import TrackRecord, LoopCandidate, TempoPoint
from flyover_music_intelligence.duplicates.scoring import (
    QualityScorer,
    MetadataScorer,
    PerformanceScorer,
    OrganizationScorer,
    KeeperScorer,
    KeeperScore,
    format_keeper_score
)


@pytest.fixture
def high_quality_track(tmp_path):
    """Create a high-quality track for testing."""
    file_path = tmp_path / "Music" / "Artist" / "Album" / "Track - Artist.flac"
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create dummy file with substantial size
    file_path.write_bytes(b"x" * (25 * 1024 * 1024))  # 25MB
    
    track = TrackRecord(
        path=file_path,
        title="Amazing Track",
        artist="Great Artist",
        album="Best Album",
        global_bpm=128.0,
        key="Am",
        energy=0.7,
        brightness=0.6,
        loop_candidates=[
            LoopCandidate(0.0, 16.0, 0.9, 0.7, 0.6, 4.0),
            LoopCandidate(32.0, 48.0, 0.85, 0.6, 0.5, 4.0),
            LoopCandidate(64.0, 80.0, 0.8, 0.8, 0.7, 4.0),
        ],
        tempo_map=[
            TempoPoint(0.0, 128.0, 1.0),
            TempoPoint(60.0, 128.5, 0.95),
            TempoPoint(120.0, 127.8, 0.93),
        ],
        genre_tags=["House", "Electronic"],
        mood_tags=["Energetic"],
        vibe_tags=["Club", "Peak Time"],
        analyzed_at=time.time()
    )
    
    return track


@pytest.fixture
def low_quality_track(tmp_path):
    """Create a low-quality track for testing."""
    file_path = tmp_path / "Downloads" / "track1_copy.mp3"
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create small file
    file_path.write_bytes(b"x" * (3 * 1024 * 1024))  # 3MB
    
    track = TrackRecord(
        path=file_path,
        title="track1",
        artist="",
        album="",
        global_bpm=None,
        key=None,
        energy=0.5,
        brightness=0.5
    )
    
    return track


def test_quality_scorer_initialization():
    """Test QualityScorer initialization."""
    scorer = QualityScorer()
    
    assert scorer.FORMAT_SCORES['.flac'] == 30
    assert scorer.BITRATE_EXCELLENT == 320


def test_quality_scorer_flac_format(high_quality_track):
    """Test scoring FLAC format."""
    scorer = QualityScorer()
    
    score, breakdown = scorer.score(high_quality_track)
    
    # FLAC should get high format score
    assert breakdown['format'] == 15.0  # Max format score
    assert breakdown['bitrate'] == 10.0  # Lossless gets full bitrate score
    assert score > 25  # High quality


def test_quality_scorer_mp3_format(low_quality_track):
    """Test scoring MP3 format."""
    scorer = QualityScorer()
    
    score, breakdown = scorer.score(low_quality_track)
    
    # MP3 should get lower format score
    assert breakdown['format'] < 15.0
    assert score < 25  # Lower quality


def test_quality_scorer_size_scoring(high_quality_track, low_quality_track):
    """Test file size scoring."""
    scorer = QualityScorer()
    
    high_score, high_breakdown = scorer.score(high_quality_track)
    low_score, low_breakdown = scorer.score(low_quality_track)
    
    # Larger file should score higher
    assert high_breakdown['size'] > low_breakdown['size']


def test_metadata_scorer_initialization():
    """Test MetadataScorer initialization."""
    scorer = MetadataScorer()
    
    assert scorer is not None


def test_metadata_scorer_complete_metadata(high_quality_track):
    """Test scoring complete metadata."""
    scorer = MetadataScorer()
    
    score, breakdown = scorer.score(high_quality_track)
    
    # Should get high core metadata score
    assert breakdown['core'] > 8  # Has title, artist, album
    assert breakdown['extended'] > 0  # Has genre, mood, vibe tags
    assert breakdown['analysis'] > 0  # Has BPM, key, analyzed_at
    assert score > 15  # High overall


def test_metadata_scorer_empty_metadata(low_quality_track):
    """Test scoring empty metadata."""
    scorer = MetadataScorer()
    
    score, breakdown = scorer.score(low_quality_track)
    
    # Should get low scores
    assert breakdown['core'] < 8  # Missing artist, album
    assert breakdown['extended'] == 0  # No tags
    assert breakdown['analysis'] == 0  # No BPM, key, analysis
    assert score < 10


def test_metadata_scorer_tag_quality():
    """Test tag quality scoring."""
    scorer = MetadataScorer()
    
    # Good tags
    good_track = TrackRecord(
        path=Path("track.mp3"),
        title="Good Title",
        artist="Artist"
    )
    
    # Bad tags (all caps)
    bad_track = TrackRecord(
        path=Path("track.mp3"),
        title="BAD TITLE ALL CAPS",
        artist="ARTIST"
    )
    
    good_score, good_breakdown = scorer.score(good_track)
    bad_score, bad_breakdown = scorer.score(bad_track)
    
    # Good track should score higher in quality
    assert good_breakdown['quality'] >= bad_breakdown['quality']


def test_performance_scorer_initialization():
    """Test PerformanceScorer initialization."""
    scorer = PerformanceScorer()
    
    assert scorer is not None


def test_performance_scorer_with_loops(high_quality_track):
    """Test scoring with loop candidates."""
    scorer = PerformanceScorer()
    
    score, breakdown = scorer.score(high_quality_track)
    
    # Should get points for loops
    assert breakdown['loops'] > 0
    assert score > 5


def test_performance_scorer_no_loops(low_quality_track):
    """Test scoring without loops."""
    scorer = PerformanceScorer()
    
    score, breakdown = scorer.score(low_quality_track)
    
    # Should get zero for loops
    assert breakdown['loops'] == 0
    assert score < 5


def test_performance_scorer_tempo_map(high_quality_track):
    """Test scoring tempo map."""
    scorer = PerformanceScorer()
    
    score, breakdown = scorer.score(high_quality_track)
    
    # Should get points for tempo map
    assert breakdown['tempo'] > 0


def test_organization_scorer_initialization():
    """Test OrganizationScorer initialization."""
    scorer = OrganizationScorer()
    
    assert scorer is not None


def test_organization_scorer_good_structure(high_quality_track):
    """Test scoring well-organized file."""
    scorer = OrganizationScorer()
    
    score, breakdown = scorer.score(high_quality_track)
    
    # Should score well for organized structure
    assert breakdown['filename'] > 5  # Clean filename
    assert breakdown['directory'] > 0  # Music directory
    assert score > 10


def test_organization_scorer_bad_structure(low_quality_track):
    """Test scoring poorly-organized file."""
    scorer = OrganizationScorer()
    
    score, breakdown = scorer.score(low_quality_track)
    
    # Should score poorly
    assert breakdown['filename'] < 10  # Poor filename
    assert breakdown['directory'] < 7  # Downloads directory
    assert score <= 15  # Total should be <= 15


def test_organization_scorer_filename_penalties():
    """Test filename quality penalties."""
    scorer = OrganizationScorer()
    
    # Test various bad filenames
    bad_filenames = [
        "Copy of track.mp3",
        "track (1).mp3",
        "untitled.mp3",
        "a.mp3",  # Too short
    ]
    
    for filename in bad_filenames:
        track = TrackRecord(path=Path(filename))
        score, breakdown = scorer.score(track)
        assert breakdown['filename'] < 10


def test_keeper_scorer_initialization():
    """Test KeeperScorer initialization."""
    scorer = KeeperScorer()
    
    assert scorer.quality_weight == 0.30
    assert scorer.metadata_weight == 0.25
    assert scorer.performance_weight == 0.25
    assert scorer.organization_weight == 0.20


def test_keeper_scorer_custom_weights():
    """Test KeeperScorer with custom weights."""
    scorer = KeeperScorer(
        quality_weight=0.5,
        metadata_weight=0.2,
        performance_weight=0.2,
        organization_weight=0.1
    )
    
    assert scorer.quality_weight == 0.5


def test_keeper_scorer_score_high_quality(high_quality_track):
    """Test scoring high-quality track."""
    scorer = KeeperScorer()
    
    score = scorer.score(high_quality_track)
    
    assert isinstance(score, KeeperScore)
    assert score.total_score > 60
    assert score.recommendation in ['keep', 'review']
    assert score.quality_score > 20
    assert score.metadata_score > 15


def test_keeper_scorer_score_low_quality(low_quality_track):
    """Test scoring low-quality track."""
    scorer = KeeperScorer()
    
    score = scorer.score(low_quality_track)
    
    assert isinstance(score, KeeperScore)
    assert score.total_score < 60
    assert score.recommendation in ['remove', 'review']


def test_keeper_scorer_score_group(high_quality_track, low_quality_track):
    """Test scoring a group of tracks."""
    scorer = KeeperScorer()
    
    tracks = [high_quality_track, low_quality_track]
    scores = scorer.score_group(tracks)
    
    assert len(scores) == 2
    # Should be sorted by score (highest first)
    assert scores[0].total_score >= scores[1].total_score


def test_keeper_scorer_recommend_keeper(high_quality_track, low_quality_track):
    """Test recommending keeper from group."""
    scorer = KeeperScorer()
    
    tracks = [low_quality_track, high_quality_track]  # Order shouldn't matter
    keeper, duplicates = scorer.recommend_keeper(tracks)
    
    # High quality should be keeper
    assert keeper == high_quality_track
    assert low_quality_track in duplicates


def test_keeper_scorer_recommend_keeper_empty():
    """Test recommending keeper with empty list."""
    scorer = KeeperScorer()
    
    with pytest.raises(ValueError, match="empty track list"):
        scorer.recommend_keeper([])


def test_keeper_scorer_recommend_keeper_single(high_quality_track):
    """Test recommending keeper with single track."""
    scorer = KeeperScorer()
    
    keeper, duplicates = scorer.recommend_keeper([high_quality_track])
    
    assert keeper == high_quality_track
    assert len(duplicates) == 0


def test_keeper_scorer_compare(high_quality_track, low_quality_track):
    """Test comparing two tracks."""
    scorer = KeeperScorer()
    
    result = scorer.compare(high_quality_track, low_quality_track)
    
    assert result['keep'] == high_quality_track
    assert result['remove'] == low_quality_track
    assert result['keep_score'] > result['remove_score']
    assert result['score_difference'] > 0
    assert len(result['reasons']) > 0
    assert result['confidence'] in ['high', 'medium']


def test_keeper_score_dataclass():
    """Test KeeperScore dataclass."""
    track = TrackRecord(path=Path("track.mp3"))
    
    score = KeeperScore(
        track=track,
        total_score=75.0,
        quality_score=25.0,
        metadata_score=20.0,
        performance_score=15.0,
        organization_score=15.0,
        breakdown={},
        recommendation='keep'
    )
    
    assert score.total_score == 75.0
    assert score.recommendation == 'keep'


def test_keeper_score_recommendation_thresholds():
    """Test recommendation thresholds."""
    scorer = KeeperScorer()
    
    # Create tracks with varying quality
    track_path = Path("track.mp3")
    
    # High score -> keep
    high_track = TrackRecord(
        path=track_path,
        title="Great Track",
        artist="Artist",
        album="Album",
        global_bpm=128.0,
        key="Am"
    )
    
    high_score = scorer.score(high_track)
    # Should be keep or review (not remove)
    assert high_score.recommendation != 'remove'


def test_format_keeper_score(high_quality_track):
    """Test formatting keeper score."""
    scorer = KeeperScorer()
    score = scorer.score(high_quality_track)
    
    formatted = format_keeper_score(score, verbose=False)
    
    assert "Track:" in formatted
    assert "Total Score:" in formatted
    assert "Recommendation:" in formatted
    assert "Score Breakdown:" in formatted


def test_format_keeper_score_verbose(high_quality_track):
    """Test formatting keeper score with verbose output."""
    scorer = KeeperScorer()
    score = scorer.score(high_quality_track)
    
    formatted = format_keeper_score(score, verbose=True)
    
    assert "Track:" in formatted
    assert "Detailed Breakdown:" in formatted


def test_quality_scorer_bitrate_extraction():
    """Test bitrate extraction from filename."""
    scorer = QualityScorer()
    
    # Test various bitrate patterns
    test_cases = [
        (Path("track_320kbps.mp3"), 320),
        (Path("track_320.mp3"), 320),
        (Path("track-128k.mp3"), 128),
        (Path("track.mp3"), None),
    ]
    
    for path, expected_bitrate in test_cases:
        bitrate = scorer._extract_bitrate_from_filename(path)
        assert bitrate == expected_bitrate


def test_metadata_scorer_bonus_for_different_title():
    """Test bonus for title different from filename."""
    scorer = MetadataScorer()
    
    # Title matches filename
    track1 = TrackRecord(
        path=Path("track.mp3"),
        title="track"
    )
    
    # Title different from filename
    track2 = TrackRecord(
        path=Path("track.mp3"),
        title="Amazing Song"
    )
    
    score1, breakdown1 = scorer.score(track1)
    score2, breakdown2 = scorer.score(track2)
    
    # Track2 should score slightly higher
    assert breakdown2['core'] >= breakdown1['core']


def test_organization_scorer_depth():
    """Test path depth scoring."""
    scorer = OrganizationScorer()
    
    # Ideal depth
    good_depth = Path("/home/user/Music/Artist/Album/track.mp3")
    track1 = TrackRecord(path=good_depth)
    
    # Too shallow
    shallow = Path("/track.mp3")
    track2 = TrackRecord(path=shallow)
    
    # Too deep
    deep = Path("/a/b/c/d/e/f/g/h/i/j/k/l/track.mp3")
    track3 = TrackRecord(path=deep)
    
    score1, breakdown1 = scorer.score(track1)
    score2, breakdown2 = scorer.score(track2)
    score3, breakdown3 = scorer.score(track3)
    
    # Good depth should score highest
    assert breakdown1['depth'] >= breakdown2['depth']
    assert breakdown1['depth'] >= breakdown3['depth']


def test_keeper_scorer_compare_reasons():
    """Test comparison reason generation."""
    scorer = KeeperScorer()
    
    # Create two very different tracks
    high_track = TrackRecord(
        path=Path("Music/Artist/Album/track.flac"),
        title="Great Track",
        artist="Artist",
        album="Album",
        global_bpm=128.0,
        key="Am",
        loop_candidates=[LoopCandidate(0, 16, 0.9)]
    )
    high_track.path.parent.mkdir(parents=True, exist_ok=True)
    high_track.path.write_bytes(b"x" * (30 * 1024 * 1024))
    
    low_track = TrackRecord(
        path=Path("Downloads/track.mp3"),
        title="track"
    )
    low_track.path.parent.mkdir(parents=True, exist_ok=True)
    low_track.path.write_bytes(b"x" * (2 * 1024 * 1024))
    
    result = scorer.compare(high_track, low_track)
    
    # Should have multiple reasons
    assert len(result['reasons']) >= 1
    assert result['confidence'] == 'high'  # Large score difference


def test_performance_scorer_loop_thresholds():
    """Test loop scoring thresholds."""
    scorer = PerformanceScorer()
    
    # Test various loop counts
    for loop_count in [0, 1, 3, 5, 8]:
        track = TrackRecord(
            path=Path("track.mp3"),
            loop_candidates=[
                LoopCandidate(i * 16, (i + 1) * 16, 0.9)
                for i in range(loop_count)
            ]
        )
        
        score, breakdown = scorer.score(track)
        
        if loop_count == 0:
            assert breakdown['loops'] == 0
        else:
            assert breakdown['loops'] > 0


def test_quality_scorer_various_formats(tmp_path):
    """Test scoring various audio formats."""
    scorer = QualityScorer()
    
    formats = ['.flac', '.wav', '.mp3', '.m4a', '.ogg']
    
    for fmt in formats:
        file_path = tmp_path / f"track{fmt}"
        file_path.write_bytes(b"x" * (10 * 1024 * 1024))
        
        track = TrackRecord(path=file_path)
        score, breakdown = scorer.score(track)
        
        # All should have valid scores
        assert 0 <= score <= 30
        assert 'format' in breakdown


def test_keeper_scorer_breakdown_structure():
    """Test keeper score breakdown structure."""
    scorer = KeeperScorer()
    track = TrackRecord(
        path=Path("track.mp3"),
        title="Track"
    )
    
    score = scorer.score(track)
    
    # Check breakdown structure
    assert 'quality' in score.breakdown
    assert 'metadata' in score.breakdown
    assert 'performance' in score.breakdown
    assert 'organization' in score.breakdown
    
    # Each category should have sub-scores
    assert isinstance(score.breakdown['quality'], dict)
    assert isinstance(score.breakdown['metadata'], dict)
