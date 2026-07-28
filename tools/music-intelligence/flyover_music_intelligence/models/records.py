"""Core data models for Music Intelligence subsystem."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class TempoPoint:
    """A point in a dynamic tempo map."""
    time_sec: float
    bpm: float
    confidence: float = 1.0


@dataclass
class LoopCandidate:
    """A potential loop region in a track."""
    start_sec: float
    end_sec: float
    beats: int
    score: float
    flag_for_review: bool = False
    user_rating: Optional[int] = None  # 1-5 stars
    notes: str = ""


@dataclass
class TrackRecord:
    """Canonical representation of a track in the catalog.
    
    Attributes:
        path: Location on disk (not identity; tracks can move)
        sha256: Content hash (part of identity)
        acoustic_fingerprint: Future: acoustic fingerprint hash
        tempo_map: List of tempo points (for dynamic tempo tracks)
        key: Musical key (e.g., "C major", "A minor")
        key_confidence: 0.0 to 1.0
        energy: 0.0 (ambient) to 1.0 (high-energy)
        brightness: 0.0 (dark/warm) to 1.0 (bright)
        danceability: 0.0 to 1.0
        vibe: Tags like ["house-compatible", "dark", "euphoric"]
        loop_candidates: Detected loop regions
        metadata: Title, artist, album, genre from tags
        warnings: Analysis issues or notes
    """
    path: Path
    size: int = 0
    modified: float = 0.0
    sha256: Optional[str] = None
    acoustic_fingerprint: Optional[str] = None
    
    # Audio analysis
    tempo_map: list[TempoPoint] = field(default_factory=list)
    global_bpm: Optional[float] = None
    bpm_stability: Optional[float] = None
    key: Optional[str] = None
    key_confidence: Optional[float] = None
    energy: Optional[float] = None
    brightness: Optional[float] = None
    danceability: Optional[float] = None
    vibe: list[str] = field(default_factory=list)
    loop_candidates: list[LoopCandidate] = field(default_factory=list)
    
    # Semantic analysis (future)
    genre_tags: list[str] = field(default_factory=list)
    mood_tags: list[str] = field(default_factory=list)
    instrumentation: list[str] = field(default_factory=list)
    vocal_instrumental: Optional[str] = None  # "vocal", "instrumental", "mixed"
    intro_outro_clean: bool = False
    
    # Metadata
    metadata: dict = field(default_factory=dict)
    
    # Warnings and notes
    warnings: list[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class DuplicateGroup:
    """A group of duplicate or near-duplicate tracks."""
    sha256: Optional[str] = None  # For exact duplicates
    fingerprint: Optional[str] = None  # For near-duplicates
    tracks: list[Path] = field(default_factory=list)
    keeper: Optional[Path] = None
    keeper_score: float = 0.0
    reason: str = ""
    action: str = "review"  # "review", "quarantine_duplicates", "skip"
