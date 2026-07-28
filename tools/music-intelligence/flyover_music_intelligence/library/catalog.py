"""Track catalog with SQLite backend (future) and JSON export."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from ..models.records import TrackRecord


class Catalog:
    """Track catalog — SQLite backend (Phase 1) or in-memory (current).
    
    Future Phase 1:
    - SQLite database with schema migrations
    - Incremental scans (skip already-analyzed tracks)
    - File watcher for moved/deleted files
    - Background scan jobs with progress and cancellation
    
    Current scaffold:
    - In-memory list of TrackRecords
    - JSON import/export
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path
        self.tracks: list[TrackRecord] = []
        
        if db_path:
            raise NotImplementedError(
                "SQLite catalog backend not yet implemented (Phase 1). "
                "Use in-memory catalog or MVP JSON catalog from "
                "tools/traktor-library/traktor_tool.py"
            )
    
    def add(self, record: TrackRecord) -> None:
        """Add a track to the catalog."""
        self.tracks.append(record)
    
    def get_by_path(self, path: Path) -> Optional[TrackRecord]:
        """Find track by path."""
        for track in self.tracks:
            if track.path == path:
                return track
        return None
    
    def get_by_hash(self, sha256: str) -> Optional[TrackRecord]:
        """Find track by content hash."""
        for track in self.tracks:
            if track.sha256 == sha256:
                return track
        return None
    
    def search(
        self,
        bpm_min: Optional[float] = None,
        bpm_max: Optional[float] = None,
        key: Optional[str] = None,
        vibe: Optional[list[str]] = None
    ) -> list[TrackRecord]:
        """Search catalog by criteria.
        
        Future Phase 5: Hybrid text/filter/embedding search.
        """
        results = []
        
        for track in self.tracks:
            # BPM filter
            if bpm_min and (not track.global_bpm or track.global_bpm < bpm_min):
                continue
            if bpm_max and (not track.global_bpm or track.global_bpm > bpm_max):
                continue
            
            # Key filter
            if key and track.key and not track.key.startswith(key):
                continue
            
            # Vibe filter (any match)
            if vibe and not any(v in track.vibe for v in vibe):
                continue
            
            results.append(track)
        
        return results
    
    def export_json(self, path: Path) -> None:
        """Export catalog to JSON (current MVP format)."""
        raise NotImplementedError(
            "Use tools/traktor-library/traktor_tool.py for JSON export. "
            "Future: integrate with SQLite export."
        )
    
    def import_json(self, path: Path) -> None:
        """Import catalog from JSON (current MVP format)."""
        raise NotImplementedError(
            "Use tools/traktor-library/traktor_tool.py for JSON import. "
            "Future: integrate with SQLite import."
        )
