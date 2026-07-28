"""Core data models for track records and analysis results."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class TempoPoint:
    """Single tempo point in dynamic tempo map.
    
    Attributes:
        time: Time in seconds
        bpm: Tempo at this point
        confidence: Confidence score (0.0-1.0)
    """
    time: float
    bpm: float
    confidence: float = 1.0


@dataclass
class LoopCandidate:
    """Detected loop candidate with quality metrics.
    
    Attributes:
        start_time: Loop start in seconds
        end_time: Loop end in seconds
        confidence: Detection confidence (0.0-1.0)
        energy: Energy level (0.0-1.0)
        brightness: Spectral brightness (0.0-1.0)
        bars: Estimated musical bars
    """
    start_time: float
    end_time: float
    confidence: float
    energy: float = 0.5
    brightness: float = 0.5
    bars: float = 4.0
    
    @property
    def duration(self) -> float:
        """Get loop duration in seconds."""
        return self.end_time - self.start_time


@dataclass
class DuplicateGroup:
    """Group of duplicate/similar tracks.
    
    Attributes:
        tracks: List of TrackRecord paths
        similarity: Similarity score (0.0-1.0)
        duplicate_type: Type of duplicate (exact, near, project-family)
    """
    tracks: list[Path]
    similarity: float
    duplicate_type: str = "exact"


@dataclass
class TrackRecord:
    """Canonical track representation with analysis results.
    
    Attributes:
        path: Path to audio file
        title: Track title
        artist: Artist name
        album: Album name
        global_bpm: Global/average BPM
        key: Musical key
        energy: Overall energy (0.0-1.0)
        brightness: Overall brightness (0.0-1.0)
        danceability: Danceability score (0.0-1.0)
        tempo_map: Dynamic tempo points
        loop_candidates: Detected loops
        vibe_tags: Vibe classifications
        genre_tags: Genre classifications
        mood_tags: Mood classifications
        file_hash: Content hash for duplicate detection
        analyzed_at: Analysis timestamp
    """
    path: Path
    title: str = ""
    artist: str = ""
    album: str = ""
    global_bpm: Optional[float] = None
    key: Optional[str] = None
    energy: float = 0.5
    brightness: float = 0.5
    danceability: float = 0.5
    tempo_map: list[TempoPoint] = field(default_factory=list)
    loop_candidates: list[LoopCandidate] = field(default_factory=list)
    vibe_tags: list[str] = field(default_factory=list)
    genre_tags: list[str] = field(default_factory=list)
    mood_tags: list[str] = field(default_factory=list)
    file_hash: Optional[str] = None
    analyzed_at: Optional[float] = None
