"""Analysis pipeline coordinator."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from ..models.records import TrackRecord
from .interfaces import AudioAnalyzer, SemanticAnalyzer


class AnalysisPipeline:
    """Coordinates audio and semantic analysis stages.
    
    Example:
        pipeline = AnalysisPipeline(audio_analyzer=LibrosaAnalyzer())
        record = pipeline.analyze(Path("song.wav"))
    """
    
    def __init__(
        self,
        audio_analyzer: Optional[AudioAnalyzer] = None,
        semantic_analyzer: Optional[SemanticAnalyzer] = None
    ):
        self.audio_analyzer = audio_analyzer
        self.semantic_analyzer = semantic_analyzer
    
    def analyze(self, path: Path, full_hash: bool = False) -> TrackRecord:
        """Run full analysis pipeline on a track.
        
        Args:
            path: Audio file path
            full_hash: If True, compute SHA-256 hash
            
        Returns:
            TrackRecord with all available analysis
        """
        if not self.audio_analyzer:
            raise NotImplementedError(
                "Audio analyzer not configured. "
                "Use MVP implementation in tools/traktor-library/traktor_tool.py "
                "or configure a LibrosaAnalyzer instance."
            )
        
        # Stage 1: Audio analysis (BPM, key, energy, loops)
        record = self.audio_analyzer.analyze(path, full_hash=full_hash)
        
        # Stage 2: Semantic analysis (genre, mood, instrumentation)
        if self.semantic_analyzer:
            record.genre_tags = self.semantic_analyzer.analyze_genre(record)
            record.mood_tags = self.semantic_analyzer.analyze_mood(record)
            record.instrumentation = self.semantic_analyzer.analyze_instrumentation(record)
            record.vocal_instrumental = self.semantic_analyzer.detect_vocal_instrumental(record)
        
        return record
    
    def batch_analyze(
        self,
        paths: list[Path],
        full_hash: bool = False,
        progress_callback: Optional[callable] = None
    ) -> list[TrackRecord]:
        """Analyze multiple tracks with optional progress reporting.
        
        Args:
            paths: List of audio file paths
            full_hash: If True, compute SHA-256 hashes
            progress_callback: Optional callback(current, total, path)
            
        Returns:
            List of TrackRecords
        """
        records = []
        total = len(paths)
        
        for i, path in enumerate(paths):
            if progress_callback:
                progress_callback(i + 1, total, path)
            
            try:
                record = self.analyze(path, full_hash=full_hash)
                records.append(record)
            except Exception as exc:
                # Create stub record with error
                record = TrackRecord(path=path)
                record.warnings.append(f"Analysis failed: {exc}")
                records.append(record)
        
        return records
