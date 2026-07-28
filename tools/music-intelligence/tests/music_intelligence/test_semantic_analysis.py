"""Tests for semantic analysis features (Phase 2)."""
from pathlib import Path
from unittest.mock import patch

import pytest

try:
    import librosa
    import numpy as np
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

from flyover_music_intelligence.analysis.semantic import LibrosaSemanticAnalyzer
from flyover_music_intelligence.models import TrackRecord


pytestmark = pytest.mark.skipif(
    not LIBROSA_AVAILABLE,
    reason="librosa not available"
)


def test_semantic_analyzer_initialization():
    """Test LibrosaSemanticAnalyzer creation."""
    analyzer = LibrosaSemanticAnalyzer(sr=22050)
    assert analyzer.sr == 22050


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_rolloff')
def test_analyze_genre_electronic(mock_rolloff, mock_centroid, mock_load):
    """Test genre analysis for electronic music."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    # High centroid + high BPM = electronic
    mock_centroid.return_value = np.array([[2500.0] * 100])
    mock_rolloff.return_value = np.array([[5000.0] * 100])
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/electronic.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=150.0
    )
    
    genres = analyzer.analyze_genre(record)
    
    assert "electronic" in genres or "drum-and-bass" in genres or "techno" in genres


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_rolloff')
def test_analyze_genre_house(mock_rolloff, mock_centroid, mock_load):
    """Test genre analysis for house music."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    # Medium centroid + house BPM
    mock_centroid.return_value = np.array([[1800.0] * 100])
    mock_rolloff.return_value = np.array([[3500.0] * 100])
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/house.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0
    )
    
    genres = analyzer.analyze_genre(record)
    
    assert "house" in genres


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_rolloff')
def test_analyze_genre_ambient(mock_rolloff, mock_centroid, mock_load):
    """Test genre analysis for ambient music."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    # Low centroid + slow BPM = ambient/downtempo
    mock_centroid.return_value = np.array([[1000.0] * 100])
    mock_rolloff.return_value = np.array([[2000.0] * 100])
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/ambient.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=80.0
    )
    
    genres = analyzer.analyze_genre(record)
    
    assert "downtempo" in genres or "ambient" in genres


def test_analyze_mood_energetic():
    """Test mood analysis for energetic track."""
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/energetic.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=140.0,
        energy=0.9,
        brightness=0.8,
        danceability=0.85
    )
    
    moods = analyzer.analyze_mood(record)
    
    assert "energetic" in moods
    assert "intense" in moods or "fast-paced" in moods


def test_analyze_mood_calm():
    """Test mood analysis for calm track."""
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/calm.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=70.0,
        energy=0.2,
        brightness=0.3,
        danceability=0.1
    )
    
    moods = analyzer.analyze_mood(record)
    
    assert "calm" in moods or "relaxed" in moods
    assert "dark" in moods or "melancholic" in moods


def test_analyze_mood_euphoric():
    """Test mood analysis for euphoric track."""
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/euphoric.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.8,
        brightness=0.9,
        danceability=0.85
    )
    
    moods = analyzer.analyze_mood(record)
    
    assert "bright" in moods or "uplifting" in moods
    assert "happy" in moods or "euphoric" in moods


def test_analyze_mood_dark_energetic():
    """Test mood analysis for dark but energetic track."""
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/dark_energy.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=145.0,
        energy=0.85,
        brightness=0.2,
        danceability=0.75
    )
    
    moods = analyzer.analyze_mood(record)
    
    assert "energetic" in moods
    assert "dark" in moods or "moody" in moods
    assert "aggressive" in moods or "intense" in moods


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.effects.hpss')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
def test_analyze_instrumentation_drums(mock_centroid, mock_hpss, mock_load):
    """Test instrumentation analysis for drum-heavy track."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    # High percussive energy
    y_harmonic = np.random.randn(22050 * 30) * 0.3
    y_percussive = np.random.randn(22050 * 30) * 1.5
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    mock_centroid.return_value = np.array([[1500.0] * 100])
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/drums.wav"),
        size=1000000,
        modified=1000.0
    )
    
    instruments = analyzer.analyze_instrumentation(record)
    
    assert "drums" in instruments or "percussion" in instruments


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.effects.hpss')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
def test_analyze_instrumentation_synth(mock_centroid, mock_hpss, mock_load):
    """Test instrumentation analysis for synth-heavy track."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    # High harmonic energy + high centroid
    y_harmonic = np.random.randn(22050 * 30) * 1.5
    y_percussive = np.random.randn(22050 * 30) * 0.3
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    mock_centroid.return_value = np.array([[2500.0] * 100])
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/synth.wav"),
        size=1000000,
        modified=1000.0
    )
    
    instruments = analyzer.analyze_instrumentation(record)
    
    assert "synth" in instruments or "pads" in instruments


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.effects.hpss')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
def test_analyze_instrumentation_with_vocals(mock_centroid, mock_hpss, mock_load):
    """Test instrumentation analysis includes vocals."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    y_harmonic = np.random.randn(22050 * 30) * 1.0
    y_percussive = np.random.randn(22050 * 30) * 0.5
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    mock_centroid.return_value = np.array([[1500.0] * 100])
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/vocal.wav"),
        size=1000000,
        modified=1000.0,
        vocal_instrumental="vocal"
    )
    
    instruments = analyzer.analyze_instrumentation(record)
    
    assert "vocals" in instruments


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.effects.hpss')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
def test_detect_vocal_instrumental_vocal(mock_centroid, mock_hpss, mock_load):
    """Test vocal detection."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    # High harmonic energy + vocal frequency range
    y_harmonic = np.random.randn(22050 * 30) * 2.5
    y_percussive = np.random.randn(22050 * 30) * 0.3
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    mock_centroid.return_value = np.array([[1500.0] * 100])  # Vocal range
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/vocal.wav"),
        size=1000000,
        modified=1000.0
    )
    
    result = analyzer.detect_vocal_instrumental(record)
    
    assert result == "vocal"


@patch('flyover_music_intelligence.analysis.semantic.librosa.load')
@patch('flyover_music_intelligence.analysis.semantic.librosa.effects.hpss')
@patch('flyover_music_intelligence.analysis.semantic.librosa.feature.spectral_centroid')
def test_detect_vocal_instrumental_instrumental(mock_centroid, mock_hpss, mock_load):
    """Test instrumental detection."""
    # Mock audio data
    mock_load.return_value = (np.random.randn(22050 * 30), 22050)
    
    # Low harmonic energy
    y_harmonic = np.random.randn(22050 * 30) * 0.3
    y_percussive = np.random.randn(22050 * 30) * 1.5
    mock_hpss.return_value = (y_harmonic, y_percussive)
    
    mock_centroid.return_value = np.array([[800.0] * 100])
    
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/fake/instrumental.wav"),
        size=1000000,
        modified=1000.0
    )
    
    result = analyzer.detect_vocal_instrumental(record)
    
    assert result == "instrumental"


def test_analyze_genre_handles_load_error():
    """Test genre analysis gracefully handles audio load errors."""
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/nonexistent/file.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0
    )
    
    # Should return empty list instead of crashing
    genres = analyzer.analyze_genre(record)
    
    assert genres == []


def test_analyze_instrumentation_handles_load_error():
    """Test instrumentation analysis gracefully handles audio load errors."""
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/nonexistent/file.wav"),
        size=1000000,
        modified=1000.0
    )
    
    # Should return empty list instead of crashing
    instruments = analyzer.analyze_instrumentation(record)
    
    assert instruments == []


def test_detect_vocal_instrumental_handles_load_error():
    """Test vocal detection gracefully handles audio load errors."""
    analyzer = LibrosaSemanticAnalyzer()
    record = TrackRecord(
        path=Path("/nonexistent/file.wav"),
        size=1000000,
        modified=1000.0
    )
    
    # Should return "unknown" instead of crashing
    result = analyzer.detect_vocal_instrumental(record)
    
    assert result == "unknown"
