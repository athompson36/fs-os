"""Tests for advanced audio analysis features (Phase 2)."""
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

# Check if librosa is available
try:
    import librosa
    import numpy as np
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

from flyover_music_intelligence.analysis.advanced import (
    AdvancedAnalyzer,
    Downbeat,
    Phrase,
    ChordSegment
)


pytestmark = pytest.mark.skipif(
    not LIBROSA_AVAILABLE,
    reason="librosa not available"
)


def create_test_audio(duration: float = 10.0, sr: int = 22050) -> Path:
    """Create a test audio file."""
    # Generate simple sine wave
    t = np.linspace(0, duration, int(sr * duration))
    y = np.sin(2 * np.pi * 440 * t)  # 440 Hz (A4)
    
    # Save to temporary file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        import soundfile as sf
        sf.write(f.name, y, sr)
        return Path(f.name)


@pytest.fixture
def test_audio():
    """Fixture providing test audio file."""
    try:
        audio_path = create_test_audio()
        yield audio_path
    finally:
        if audio_path.exists():
            audio_path.unlink()


def test_advanced_analyzer_initialization():
    """Test AdvancedAnalyzer creation."""
    analyzer = AdvancedAnalyzer(sr=22050)
    assert analyzer.sr == 22050


@patch('flyover_music_intelligence.analysis.advanced.librosa.load')
@patch('flyover_music_intelligence.analysis.advanced.librosa.beat.beat_track')
def test_detect_downbeats(mock_beat_track, mock_load):
    """Test downbeat detection."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 10), 22050)
    
    # Mock beat tracking (return 40 beats over 10 seconds)
    mock_beat_track.return_value = (120.0, np.linspace(0, 10, 40))
    
    analyzer = AdvancedAnalyzer()
    audio_path = Path("/fake/audio.wav")
    
    downbeats = analyzer.detect_downbeats(audio_path)
    
    assert len(downbeats) == 40
    assert all(isinstance(db, Downbeat) for db in downbeats)
    assert all(0 <= db.confidence <= 1.0 for db in downbeats)
    assert all(1 <= db.beat_number <= 4 for db in downbeats)
    
    # Check downbeat pattern (every 4th beat)
    downbeat_indices = [i for i, db in enumerate(downbeats) if db.beat_number == 1]
    assert len(downbeat_indices) == 10  # 40 beats / 4 = 10 downbeats


@patch('flyover_music_intelligence.analysis.advanced.librosa.load')
@patch('flyover_music_intelligence.analysis.advanced.librosa.onset.onset_strength')
@patch('flyover_music_intelligence.analysis.advanced.librosa.util.peak_pick')
@patch('flyover_music_intelligence.analysis.advanced.librosa.frames_to_time')
@patch('flyover_music_intelligence.analysis.advanced.librosa.get_duration')
def test_detect_phrases(mock_duration, mock_frames_to_time, mock_peak_pick, mock_onset, mock_load):
    """Test phrase boundary detection."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 60), 22050)
    mock_duration.return_value = 60.0
    
    # Mock onset strength
    mock_onset.return_value = np.random.randn(100)
    
    # Mock phrase boundaries at 10s, 25s, 40s, 55s
    mock_peak_pick.return_value = np.array([10, 25, 40, 55])
    mock_frames_to_time.return_value = np.array([10.0, 25.0, 40.0, 55.0])
    
    analyzer = AdvancedAnalyzer()
    audio_path = Path("/fake/audio.wav")
    
    phrases = analyzer.detect_phrases(audio_path, min_phrase_length=8.0)
    
    assert len(phrases) > 0
    assert all(isinstance(p, Phrase) for p in phrases)
    assert all(p.phrase_type in ["intro", "verse", "chorus", "bridge", "outro"] for p in phrases)
    assert all(0 <= p.confidence <= 1.0 for p in phrases)
    
    # Check phrases are sequential
    for i in range(len(phrases) - 1):
        assert phrases[i].end_sec <= phrases[i + 1].start_sec


@patch('flyover_music_intelligence.analysis.advanced.librosa.load')
@patch('flyover_music_intelligence.analysis.advanced.librosa.feature.chroma_cqt')
@patch('flyover_music_intelligence.analysis.advanced.librosa.get_duration')
def test_detect_chords(mock_duration, mock_chroma, mock_load):
    """Test chord detection."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    mock_duration.return_value = 30.0
    
    # Mock chromagram (12 pitch classes x 100 frames)
    chroma_data = np.random.randn(12, 100)
    # Make C (index 0) dominant for first half, G (index 7) for second half
    chroma_data[0, :50] = 2.0
    chroma_data[7, 50:] = 2.0
    mock_chroma.return_value = chroma_data
    
    analyzer = AdvancedAnalyzer()
    audio_path = Path("/fake/audio.wav")
    
    chords = analyzer.detect_chords(audio_path)
    
    assert len(chords) > 0
    assert all(isinstance(c, ChordSegment) for c in chords)
    assert all(c.root in ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'] for c in chords)
    assert all(c.quality in ['major', 'minor', '7', 'maj7'] for c in chords)
    assert all(0 <= c.confidence <= 1.0 for c in chords)
    
    # Check chords are sequential
    for i in range(len(chords) - 1):
        assert chords[i].end_sec <= chords[i + 1].start_sec


@patch('flyover_music_intelligence.analysis.advanced.librosa.load')
@patch('flyover_music_intelligence.analysis.advanced.librosa.effects.hpss')
def test_detect_vocal_instrumental(mock_hpss, mock_load):
    """Test vocal/instrumental classification."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    analyzer = AdvancedAnalyzer()
    audio_path = Path("/fake/audio.wav")
    
    # Test 1: High harmonic energy (vocal)
    y_harmonic = np.random.randn(22050 * 30) * 2.0
    y_percussive = np.random.randn(22050 * 30) * 0.5
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    result = analyzer.detect_vocal_instrumental(audio_path)
    assert result == "vocal"
    
    # Test 2: Low harmonic energy (instrumental)
    y_harmonic = np.random.randn(22050 * 30) * 0.3
    y_percussive = np.random.randn(22050 * 30) * 1.0
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    result = analyzer.detect_vocal_instrumental(audio_path)
    assert result == "instrumental"
    
    # Test 3: Balanced (mixed)
    y_harmonic = np.random.randn(22050 * 30) * 1.0
    y_percussive = np.random.randn(22050 * 30) * 1.0
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    result = analyzer.detect_vocal_instrumental(audio_path)
    assert result == "mixed"


@patch('flyover_music_intelligence.analysis.advanced.librosa.load')
@patch('flyover_music_intelligence.analysis.advanced.librosa.get_duration')
@patch('flyover_music_intelligence.analysis.advanced.librosa.feature.rms')
@patch('flyover_music_intelligence.analysis.advanced.librosa.amplitude_to_db')
@patch('flyover_music_intelligence.analysis.advanced.librosa.feature.spectral_flatness')
def test_detect_clean_intro_outro(mock_flatness, mock_db, mock_rms, mock_duration, mock_load):
    """Test clean intro/outro detection."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 60), 22050)
    mock_duration.return_value = 60.0
    
    # Mock RMS (silent intro, loud outro)
    mock_rms.return_value = np.array([np.ones(100) * 0.01])  # Very quiet
    
    # Mock amplitude to dB (below threshold)
    mock_db.return_value = np.ones(100) * -50.0
    
    # Mock spectral flatness (low = clean)
    mock_flatness.return_value = np.array([np.ones(100) * 0.05])
    
    analyzer = AdvancedAnalyzer()
    audio_path = Path("/fake/audio.wav")
    
    result = analyzer.detect_clean_intro_outro(audio_path)
    
    assert isinstance(result, dict)
    assert "clean_intro" in result
    assert "clean_outro" in result
    assert isinstance(result["clean_intro"], bool)
    assert isinstance(result["clean_outro"], bool)


@patch('flyover_music_intelligence.analysis.advanced.librosa.load')
@patch('flyover_music_intelligence.analysis.advanced.librosa.get_duration')
@patch('flyover_music_intelligence.analysis.advanced.librosa.beat.beat_track')
@patch('flyover_music_intelligence.analysis.advanced.librosa.onset.onset_strength')
def test_estimate_tempo_curve(mock_onset, mock_beat_track, mock_duration, mock_load):
    """Test tempo curve estimation."""
    # Mock audio data (60 seconds)
    mock_load.return_value = (np.random.randn(22050 * 60), 22050)
    mock_duration.return_value = 60.0
    
    # Mock beat tracking (varying tempo)
    mock_beat_track.return_value = (120.0, np.array([]))
    
    # Mock onset strength
    mock_onset.return_value = np.random.randn(100) * 0.5 + 1.0
    
    analyzer = AdvancedAnalyzer()
    audio_path = Path("/fake/audio.wav")
    
    tempo_curve = analyzer.estimate_tempo_curve(audio_path, window_size=10.0)
    
    assert len(tempo_curve) > 0
    assert all(isinstance(t, tuple) and len(t) == 3 for t in tempo_curve)
    
    for time, bpm, confidence in tempo_curve:
        assert 0 <= time <= 60.0
        assert 60 <= bpm <= 200  # Reasonable BPM range
        assert 0 <= confidence <= 1.0
