"""Traktor collection adapter — parse/diff/export collection.nml."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from ..models.records import TrackRecord, TempoPoint
from .base import DJLibraryAdapter
from .traktor_parser import TraktorCollectionParser, TraktorCollectionDiff, TraktorTrack
from .traktor_exporter import TraktorCollectionExporter, CollectionExportPreview


class TraktorAdapter(DJLibraryAdapter):
    """Traktor collection.nml adapter.
    
    Phase 3 feature: Parse Traktor's collection.nml XML format.
    
    Preserves:
    - Cue points
    - Beat grids
    - Comments and tags
    - Ratings (1-5 stars)
    - Play counts and last played date
    - Colored stripes
    - Import date
    
    Safety:
    - Never overwrites original collection.nml
    - Exports to new file with review workflow
    - Diff shows exact changes before export
    """
    
    def parse_collection(self, path: Path) -> list[TrackRecord]:
        """Parse Traktor collection.nml and extract track records.
        
        Args:
            path: Path to collection.nml
            
        Returns:
            List of TrackRecords with Traktor-specific metadata
        """
        parser = TraktorCollectionParser()
        traktor_tracks = parser.parse(path)
        
        # Convert to TrackRecords
        records = []
        for tt in traktor_tracks:
            record = self._traktor_to_record(tt)
            records.append(record)
        
        return records
    
    def _traktor_to_record(self, tt: TraktorTrack) -> TrackRecord:
        """Convert TraktorTrack to TrackRecord.
        
        Args:
            tt: TraktorTrack
            
        Returns:
            TrackRecord
        """
        # Extract tempo map from beat grid
        tempo_map = []
        if tt.beat_grid:
            tempo_map.append(TempoPoint(
                time_sec=tt.beat_grid.first_beat_pos,
                bpm=tt.beat_grid.bpm,
                confidence=tt.beat_grid.bpm_quality
            ))
        
        # Build metadata dict with Traktor-specific fields
        metadata = {
            'title': tt.title,
            'artist': tt.artist,
            'album': tt.album,
            'genre': tt.genre,
            'label': tt.label,
            'remix': tt.remix,
            'comment': tt.comment,
            'traktor_rating': tt.rating,
            'traktor_rating_stars': tt.get_rating_stars(),
            'traktor_play_count': tt.play_count,
            'traktor_import_date': tt.import_date,
            'traktor_last_played': tt.last_played,
            'traktor_release_date': tt.release_date,
            'traktor_color': tt.color,
            'traktor_cues': [
                {
                    'name': cue.name,
                    'type': cue.type,
                    'start': cue.start,
                    'length': cue.length,
                    'hotcue': cue.hotcue,
                    'color': cue.color
                }
                for cue in tt.cues
            ],
            'traktor_stripes': [
                {
                    'start': stripe.start,
                    'length': stripe.length,
                    'color': stripe.color
                }
                for stripe in tt.stripes
            ]
        }
        
        return TrackRecord(
            path=tt.location,
            size=tt.file_size,
            modified=0.0,  # Not available from collection.nml
            global_bpm=tt.beat_grid.bpm if tt.beat_grid else None,
            key=tt.key,
            tempo_map=tempo_map,
            metadata=metadata
        )
    
    def export_collection(
        self,
        tracks: list[TrackRecord],
        output: Path,
        preserve_metadata: bool = True
    ) -> Path:
        """Export track records to Traktor collection.nml format.
        
        Args:
            tracks: TrackRecords to export
            output: Output collection.nml path
            preserve_metadata: If True, preserve cues/grids/comments/play counts
            
        Returns:
            Path to exported collection.nml
        """
        exporter = TraktorCollectionExporter()
        return exporter.export(tracks, output, preserve_metadata)
    
    def export_with_backup(
        self,
        tracks: list[TrackRecord],
        output: Path,
        backup_dir: Optional[Path] = None,
        preserve_metadata: bool = True
    ) -> tuple[Path, Optional[Path]]:
        """Export collection with automatic backup of existing file.
        
        Args:
            tracks: TrackRecords to export
            output: Output collection.nml path
            backup_dir: Backup directory (defaults to output.parent / 'backups')
            preserve_metadata: If True, preserve Traktor-specific metadata
            
        Returns:
            Tuple of (exported_path, backup_path)
        """
        exporter = TraktorCollectionExporter()
        return exporter.export_with_backup(tracks, output, backup_dir, preserve_metadata)
    
    def preview_export(
        self,
        tracks: list[TrackRecord],
        preserve_metadata: bool = True
    ) -> str:
        """Preview export as XML string without writing to file.
        
        Args:
            tracks: TrackRecords to export
            preserve_metadata: If True, preserve Traktor-specific metadata
            
        Returns:
            XML string of collection.nml
        """
        exporter = TraktorCollectionExporter()
        return exporter.preview_export(tracks, preserve_metadata)
    
    def preview_changes(
        self,
        original_collection: Path,
        new_tracks: list[TrackRecord]
    ) -> dict:
        """Preview changes before exporting over existing collection.
        
        Args:
            original_collection: Path to original collection.nml
            new_tracks: New TrackRecords to be exported
            
        Returns:
            Dict with change summary and details
        """
        # Parse original collection
        original_tracks = self.parse_collection(original_collection)
        
        # Preview changes
        previewer = CollectionExportPreview()
        return previewer.preview_changes(original_tracks, new_tracks)
    
    def diff_collections(
        self,
        collection_a: Path,
        collection_b: Path
    ) -> dict:
        """Compare two Traktor collection files.
        
        Args:
            collection_a: Path to first collection.nml (baseline)
            collection_b: Path to second collection.nml (comparison)
        
        Returns:
            Dict with:
            - added_tracks: Tracks in B but not in A
            - removed_tracks: Tracks in A but not in B
            - modified_tracks: Tracks present in both with changes
            - summary: Counts of changes
        """
        parser = TraktorCollectionParser()
        differ = TraktorCollectionDiff()
        
        tracks_a = parser.parse(collection_a)
        tracks_b = parser.parse(collection_b)
        
        return differ.diff(tracks_a, tracks_b)
    
    def extract_cues(self, track_xml: str) -> list[dict]:
        """Extract cue points from Traktor track XML.
        
        Phase 3 helper method.
        """
        raise NotImplementedError("Traktor cue extraction (Phase 3)")
    
    def extract_grid(self, track_xml: str) -> dict:
        """Extract beat grid from Traktor track XML.
        
        Phase 3 helper method.
        """
        raise NotImplementedError("Traktor beat grid extraction (Phase 3)")
    
    def extract_stripes(self, track_xml: str) -> list[dict]:
        """Extract colored stripes from Traktor track XML.
        
        Phase 3 helper method.
        """
        raise NotImplementedError("Traktor stripe extraction (Phase 3)")
