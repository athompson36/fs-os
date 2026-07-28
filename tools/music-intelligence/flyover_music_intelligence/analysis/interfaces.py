"""Analysis interface contracts."""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ..models.records import TrackRecord


class AudioAnalyzer(ABC):
    """DSP-based audio analysis: BPM, key, energy, loops.
    
    Current MVP implementation in tools/traktor-library/traktor_tool.py.
    Future: move to this interface with pluggable backends (librosa, essentia, madmom).
    """
    
    @abstractmethod
    def analyze(self, path: Path, full_hash: bool = False) -> TrackRecord:
        """Analyze audio file and return track record.
        
        Args:
            path: Audio file path
            full_hash: If True, compute full SHA-256 hash (slower)
            
        Returns:
            TrackRecord with BPM, key, energy, vibe, loop candidates
        """
        raise NotImplementedError


class SemanticAnalyzer(ABC):
    """Semantic analysis: genre, mood, instrumentation, embeddings.
    
    Future implementation: use pre-trained models or local inference.
    """
    
    @abstractmethod
    def analyze_genre(self, record: TrackRecord) -> list[str]:
        """Predict genre tags from audio features or embeddings."""
        raise NotImplementedError
    
    @abstractmethod
    def analyze_mood(self, record: TrackRecord) -> list[str]:
        """Predict mood tags (happy, melancholic, energetic, chill, etc.)."""
        raise NotImplementedError
    
    @abstractmethod
    def analyze_instrumentation(self, record: TrackRecord) -> list[str]:
        """Detect instruments (vocals, drums, bass, synth, guitar, etc.)."""
        raise NotImplementedError
    
    @abstractmethod
    def detect_vocal_instrumental(self, record: TrackRecord) -> str:
        """Classify as "vocal", "instrumental", or "mixed"."""
        raise NotImplementedError
