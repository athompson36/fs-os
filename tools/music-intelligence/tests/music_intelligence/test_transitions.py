"""Tests for phrase-aware transition suggestions (Phase 2)."""
from pathlib import Path

import pytest

from flyover_music_intelligence.recommendations import TransitionEngine, TransitionPoint
from flyover_music_intelligence.models import TrackRecord
from flyover_music_intelligence.analysis.advanced import Phrase


def test_transition_engine_initialization():
    """Test TransitionEngine creation."""
    engine = TransitionEngine()
    assert engine is not None


def test_basic_transition_suggestions():
    """Test basic transitions without phrase data."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0
    )
    
    incoming = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=130.0
    )
    
    suggestions = engine.suggest_transitions(outgoing, incoming)
    
    assert len(suggestions) > 0
    assert all(isinstance(s, TransitionPoint) for s in suggestions)
    assert all(0 <= s.score <= 1.0 for s in suggestions)


def test_phrase_aware_chorus_to_chorus():
    """Test phrase-aware transition: chorus to chorus."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.8
    )
    
    incoming = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=130.0,
        energy=0.85
    )
    
    outgoing_phrases = [
        Phrase(0.0, 10.0, "intro", 0.9),
        Phrase(10.0, 30.0, "verse", 0.8),
        Phrase(30.0, 50.0, "chorus", 0.9),
        Phrase(50.0, 70.0, "verse", 0.8),
        Phrase(70.0, 90.0, "chorus", 0.9),
    ]
    
    incoming_phrases = [
        Phrase(0.0, 8.0, "intro", 0.9),
        Phrase(8.0, 25.0, "verse", 0.8),
        Phrase(25.0, 45.0, "chorus", 0.9),
    ]
    
    suggestions = engine.suggest_transitions(
        outgoing,
        incoming,
        outgoing_phrases,
        incoming_phrases
    )
    
    assert len(suggestions) > 0
    
    # Find chorus-to-chorus transitions
    chorus_transitions = [
        s for s in suggestions
        if "chorus_to_chorus" in s.transition_type
    ]
    
    assert len(chorus_transitions) > 0
    # Chorus-to-chorus should have high score
    assert max(s.score for s in chorus_transitions) > 0.7


def test_phrase_aware_breakdown_to_buildup():
    """Test phrase-aware transition: breakdown to buildup."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.6
    )
    
    incoming = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.75
    )
    
    outgoing_phrases = [
        Phrase(30.0, 50.0, "breakdown", 0.85),
    ]
    
    incoming_phrases = [
        Phrase(10.0, 25.0, "buildup", 0.9),
    ]
    
    suggestions = engine.suggest_transitions(
        outgoing,
        incoming,
        outgoing_phrases,
        incoming_phrases
    )
    
    assert len(suggestions) > 0
    
    # Breakdown-to-buildup should have perfect compatibility
    breakdown_buildup = [
        s for s in suggestions
        if "breakdown_to_buildup" in s.transition_type
    ]
    
    assert len(breakdown_buildup) > 0
    assert max(s.score for s in breakdown_buildup) >= 0.9


def test_phrase_aware_outro_to_intro():
    """Test phrase-aware transition: outro to intro."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=125.0
    )
    
    incoming = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=127.0
    )
    
    outgoing_phrases = [
        Phrase(90.0, 110.0, "outro", 0.9),
    ]
    
    incoming_phrases = [
        Phrase(0.0, 10.0, "intro", 0.9),
    ]
    
    suggestions = engine.suggest_transitions(
        outgoing,
        incoming,
        outgoing_phrases,
        incoming_phrases
    )
    
    assert len(suggestions) > 0
    
    # Outro-to-intro should have perfect compatibility
    outro_intro = [
        s for s in suggestions
        if "outro_to_intro" in s.transition_type
    ]
    
    assert len(outro_intro) > 0
    assert max(s.score for s in outro_intro) >= 0.9


def test_phrase_compatibility_scoring():
    """Test phrase compatibility matrix."""
    engine = TransitionEngine()
    
    # Perfect compatibility
    assert engine._phrase_compatibility("chorus", "chorus") == 1.0
    assert engine._phrase_compatibility("breakdown", "buildup") == 1.0
    assert engine._phrase_compatibility("outro", "intro") == 1.0
    
    # Good compatibility
    assert engine._phrase_compatibility("verse", "chorus") >= 0.8
    assert engine._phrase_compatibility("buildup", "chorus") == 1.0
    
    # Moderate compatibility
    assert 0.3 <= engine._phrase_compatibility("buildup", "breakdown") <= 0.6


def test_transition_description_generation():
    """Test transition description generation."""
    engine = TransitionEngine()
    
    desc = engine._describe_transition("chorus", "chorus", 0.95)
    assert "Excellent" in desc
    assert "chorus" in desc.lower()
    
    desc = engine._describe_transition("breakdown", "buildup", 0.85)
    assert "energy progression" in desc.lower() or "tension" in desc.lower()
    
    desc = engine._describe_transition("verse", "bridge", 0.65)
    assert "Good" in desc or "Moderate" in desc


def test_suggestions_sorted_by_score():
    """Test that suggestions are sorted by score (highest first)."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.8
    )
    
    incoming = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=130.0,
        energy=0.85
    )
    
    outgoing_phrases = [
        Phrase(10.0, 30.0, "verse", 0.8),
        Phrase(30.0, 50.0, "chorus", 0.9),
        Phrase(50.0, 60.0, "breakdown", 0.85),
    ]
    
    incoming_phrases = [
        Phrase(0.0, 10.0, "intro", 0.9),
        Phrase(10.0, 30.0, "verse", 0.8),
        Phrase(30.0, 50.0, "chorus", 0.9),
    ]
    
    suggestions = engine.suggest_transitions(
        outgoing,
        incoming,
        outgoing_phrases,
        incoming_phrases
    )
    
    # Verify sorting (highest score first)
    for i in range(len(suggestions) - 1):
        assert suggestions[i].score >= suggestions[i + 1].score


def test_suggestions_limited_to_top_five():
    """Test that suggestions are limited to top 5."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0
    )
    
    incoming = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=130.0
    )
    
    # Create many phrases to generate more than 5 suggestions
    outgoing_phrases = [
        Phrase(float(i * 10), float((i + 1) * 10), "verse", 0.8)
        for i in range(10)
    ]
    
    incoming_phrases = [
        Phrase(float(i * 10), float((i + 1) * 10), "chorus", 0.9)
        for i in range(10)
    ]
    
    suggestions = engine.suggest_transitions(
        outgoing,
        incoming,
        outgoing_phrases,
        incoming_phrases
    )
    
    assert len(suggestions) <= 5


def test_tempo_affects_transition_score():
    """Test that tempo difference affects transition score."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0
    )
    
    # Similar tempo
    incoming_similar = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=130.0  # +2 BPM
    )
    
    # Different tempo
    incoming_different = TrackRecord(
        path=Path("/fake/track3.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=150.0  # +22 BPM
    )
    
    phrases_out = [Phrase(30.0, 50.0, "chorus", 0.9)]
    phrases_in = [Phrase(25.0, 45.0, "chorus", 0.9)]
    
    suggestions_similar = engine.suggest_transitions(
        outgoing,
        incoming_similar,
        phrases_out,
        phrases_in
    )
    
    suggestions_different = engine.suggest_transitions(
        outgoing,
        incoming_different,
        phrases_out,
        phrases_in
    )
    
    # Similar tempo should have higher score
    assert max(s.score for s in suggestions_similar) > max(s.score for s in suggestions_different)


def test_energy_affects_transition_score():
    """Test that energy difference affects transition score."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.8
    )
    
    # Similar energy
    incoming_similar = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.82
    )
    
    # Different energy
    incoming_different = TrackRecord(
        path=Path("/fake/track3.wav"),
        size=1000000,
        modified=1000.0,
        global_bpm=128.0,
        energy=0.3
    )
    
    phrases_out = [Phrase(30.0, 50.0, "chorus", 0.9)]
    phrases_in = [Phrase(25.0, 45.0, "chorus", 0.9)]
    
    suggestions_similar = engine.suggest_transitions(
        outgoing,
        incoming_similar,
        phrases_out,
        phrases_in
    )
    
    suggestions_different = engine.suggest_transitions(
        outgoing,
        incoming_different,
        phrases_out,
        phrases_in
    )
    
    # Similar energy should have higher score
    assert max(s.score for s in suggestions_similar) > max(s.score for s in suggestions_different)


def test_spectral_overlap_placeholder():
    """Test spectral overlap analysis (Phase 2 placeholder)."""
    engine = TransitionEngine()
    
    outgoing = TrackRecord(
        path=Path("/fake/track1.wav"),
        size=1000000,
        modified=1000.0
    )
    
    incoming = TrackRecord(
        path=Path("/fake/track2.wav"),
        size=1000000,
        modified=1000.0
    )
    
    result = engine.suggest_spectral_overlap(outgoing, incoming)
    
    assert isinstance(result, dict)
    assert "spectral_overlap" in result
    assert "suggested_eq" in result
    assert 0 <= result["spectral_overlap"] <= 1.0
