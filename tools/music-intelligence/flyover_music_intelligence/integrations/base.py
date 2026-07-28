"""Base adapter interface for DJ platforms."""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from ..models.records import TrackRecord


class DJLibraryAdapter(ABC):
    """Base interface for DJ platform library adapters.
    
    Implementations: TraktorAdapter, RekordboxAdapter, SeratoAdapter, EngineDJAdapter
    """
    
    @abstractmethod
    def parse_collection(self, path: Path) -> list[TrackRecord]:
        """Parse DJ platform collection file and extract track records.
        
        Args:
            path: Collection file path (e.g., collection.nml for Traktor)
            
        Returns:
            List of TrackRecords with metadata, cues, grids, comments
        """
        raise NotImplementedError
    
    @abstractmethod
    def export_collection(
        self,
        tracks: list[TrackRecord],
        output: Path,
        preserve_metadata: bool = True
    ) -> Path:
        """Export track records to DJ platform collection format.
        
        Args:
            tracks: TrackRecords to export
            output: Output collection file path
            preserve_metadata: If True, preserve cues, grids, comments, play counts
            
        Returns:
            Path to exported collection file
        """
        raise NotImplementedError
    
    @abstractmethod
    def diff_collections(
        self,
        collection_a: Path,
        collection_b: Path
    ) -> dict:
        """Compare two collection files and return diff.
        
        Returns:
            Dict with: added_tracks, removed_tracks, modified_tracks, metadata_changes
        """
        raise NotImplementedError
    
    def backup_collection(self, collection: Path, destination: Path) -> Path:
        """Create checksummed backup of collection file.
        
        Default implementation: copy file + SHA-256 manifest.
        Override for platform-specific backup logic.
        """
        raise NotImplementedError(
            "Use tools/traktor-library/traktor_tool.py backup command "
            "for Traktor collection backups."
        )
