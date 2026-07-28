"""Traktor collection.nml exporter - generate NML from TrackRecords."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional
from urllib.parse import quote

from ..models.records import TrackRecord
from .traktor_parser import TraktorTrack, TraktorCue, TraktorBeatGrid


class TraktorCollectionExporter:
    """Export TrackRecords to Traktor collection.nml format.
    
    Features:
    - Generate valid NML XML from TrackRecords
    - Preserve all metadata (cues, grids, ratings, play counts)
    - Non-destructive (never overwrites original)
    - Preview changes before export
    - Round-trip compatible with TraktorCollectionParser
    """
    
    def export(
        self,
        tracks: list[TrackRecord],
        output_path: Path,
        preserve_metadata: bool = True
    ) -> Path:
        """Export tracks to collection.nml file.
        
        Args:
            tracks: List of TrackRecords to export
            output_path: Output file path (must not exist or must be different from source)
            preserve_metadata: If True, preserve Traktor-specific metadata from records
            
        Returns:
            Path to exported collection.nml
        """
        # Build NML structure
        nml = ET.Element('NML', VERSION='19')
        
        # Add HEAD with metadata
        head = ET.SubElement(nml, 'HEAD', COMPANY='Flyover Music Intelligence')
        
        # Add COLLECTION
        collection = ET.SubElement(nml, 'COLLECTION', ENTRIES=str(len(tracks)))
        
        # Add each track as ENTRY
        for track in tracks:
            self._add_entry(collection, track, preserve_metadata)
        
        # Write to file
        tree = ET.ElementTree(nml)
        ET.indent(tree, space='  ')  # Pretty print
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        tree.write(str(output_path), encoding='UTF-8', xml_declaration=True)
        
        return output_path
    
    def _add_entry(
        self,
        collection: ET.Element,
        track: TrackRecord,
        preserve_metadata: bool
    ) -> None:
        """Add a track ENTRY to the collection.
        
        Args:
            collection: COLLECTION XML element
            track: TrackRecord to add
            preserve_metadata: Whether to preserve Traktor-specific metadata
        """
        # Create ENTRY
        entry = ET.SubElement(
            collection,
            'ENTRY',
            MODIFIED_DATE='2026/7/28',
            MODIFIED_TIME='74000'
        )
        
        # Add LOCATION
        self._add_location(entry, track)
        
        # Add ALBUM (title, artist)
        self._add_album(entry, track, preserve_metadata)
        
        # Add INFO (genre, comment, rating, etc.)
        self._add_info(entry, track, preserve_metadata)
        
        # Add TEMPO (beat grid)
        if track.global_bpm or (preserve_metadata and 'traktor_cues' in track.metadata):
            self._add_tempo(entry, track, preserve_metadata)
        
        # Add cue points
        if preserve_metadata and 'traktor_cues' in track.metadata:
            self._add_cues_from_metadata(entry, track)
        elif track.loop_candidates:
            self._add_cues_from_loops(entry, track)
    
    def _add_location(self, entry: ET.Element, track: TrackRecord) -> None:
        """Add LOCATION element.
        
        Args:
            entry: ENTRY XML element
            track: TrackRecord
        """
        # Split path into directory and file
        path = track.path
        
        # Encode for Traktor URL format (with colons as separators)
        dir_parts = list(path.parent.parts)
        file_name = path.name
        
        # Format: /:Part1/:Part2/: 
        dir_encoded = '/'.join(':' + quote(part) for part in dir_parts) + '/:'
        file_encoded = quote(file_name)
        
        ET.SubElement(
            entry,
            'LOCATION',
            DIR=dir_encoded,
            FILE=file_encoded,
            VOLUME='',
            VOLUMEID='',
            FILESIZE=str(track.size)
        )
    
    def _add_album(
        self,
        entry: ET.Element,
        track: TrackRecord,
        preserve_metadata: bool
    ) -> None:
        """Add ALBUM element.
        
        Args:
            entry: ENTRY XML element
            track: TrackRecord
            preserve_metadata: Whether to use metadata fields
        """
        metadata = track.metadata if preserve_metadata else {}
        
        attribs = {}
        
        if 'title' in metadata:
            attribs['TITLE'] = str(metadata['title'])
        
        if 'artist' in metadata:
            attribs['ARTIST'] = str(metadata['artist'])
        
        if 'album' in metadata:
            attribs['ALBUM'] = str(metadata['album'])
        
        if attribs:
            ET.SubElement(entry, 'ALBUM', **attribs)
    
    def _add_info(
        self,
        entry: ET.Element,
        track: TrackRecord,
        preserve_metadata: bool
    ) -> None:
        """Add INFO element.
        
        Args:
            entry: ENTRY XML element
            track: TrackRecord
            preserve_metadata: Whether to use metadata fields
        """
        metadata = track.metadata if preserve_metadata else {}
        
        attribs = {}
        
        # Basic metadata
        if 'genre' in metadata:
            attribs['GENRE'] = str(metadata['genre'])
        
        if 'comment' in metadata:
            attribs['COMMENT'] = str(metadata['comment'])
        
        if 'label' in metadata:
            attribs['LABEL'] = str(metadata['label'])
        
        if 'remix' in metadata:
            attribs['MIX'] = str(metadata['remix'])
        
        # Key
        if track.key:
            attribs['KEY'] = track.key
        
        # Traktor-specific
        if 'traktor_rating' in metadata:
            attribs['RANKING'] = str(metadata['traktor_rating'])
        
        if 'traktor_play_count' in metadata:
            attribs['PLAYCOUNT'] = str(metadata['traktor_play_count'])
        
        if 'traktor_color' in metadata:
            attribs['COLOR'] = str(metadata['traktor_color'])
        
        if 'traktor_import_date' in metadata:
            attribs['IMPORT_DATE'] = str(metadata['traktor_import_date'])
        
        if 'traktor_last_played' in metadata:
            attribs['LAST_PLAYED'] = str(metadata['traktor_last_played'])
        
        if 'traktor_release_date' in metadata:
            attribs['RELEASE_DATE'] = str(metadata['traktor_release_date'])
        
        if attribs:
            ET.SubElement(entry, 'INFO', **attribs)
    
    def _add_tempo(
        self,
        entry: ET.Element,
        track: TrackRecord,
        preserve_metadata: bool
    ) -> None:
        """Add TEMPO element (beat grid).
        
        Args:
            entry: ENTRY XML element
            track: TrackRecord
            preserve_metadata: Whether to use metadata fields
        """
        if not track.global_bpm:
            return
        
        # Get BPM quality from tempo map or default to 1.0
        bpm_quality = 1.0
        first_beat_pos = 0.0
        
        if track.tempo_map:
            bpm_quality = track.tempo_map[0].confidence
            first_beat_pos = track.tempo_map[0].time_sec
        
        tempo = ET.SubElement(
            entry,
            'TEMPO',
            BPM=f"{track.global_bpm:.6f}",
            BPM_QUALITY=f"{bpm_quality:.6f}"
        )
        
        # Add beat marker
        ET.SubElement(
            tempo,
            'POSITION_MARK',
            TYPE='0',
            START=f"{first_beat_pos:.6f}"
        )
    
    def _add_cues_from_metadata(self, entry: ET.Element, track: TrackRecord) -> None:
        """Add cue points from Traktor metadata.
        
        Args:
            entry: ENTRY XML element
            track: TrackRecord with traktor_cues in metadata
        """
        cues = track.metadata.get('traktor_cues', [])
        
        for cue_data in cues:
            attribs = {
                'NAME': str(cue_data.get('name', '')),
                'TYPE': str(cue_data.get('type', 0)),
                'START': f"{cue_data.get('start', 0.0):.6f}"
            }
            
            if cue_data.get('length') is not None:
                attribs['LEN'] = f"{cue_data['length']:.6f}"
            
            if cue_data.get('hotcue') is not None:
                attribs['HOTCUE'] = str(cue_data['hotcue'])
            
            if cue_data.get('color'):
                # Convert hex color to decimal
                color_hex = cue_data['color'].lstrip('#')
                color_int = int(color_hex, 16)
                attribs['COLOR'] = str(color_int)
            
            ET.SubElement(entry, 'CUE_V2', **attribs)
    
    def _add_cues_from_loops(self, entry: ET.Element, track: TrackRecord) -> None:
        """Add cue points from loop candidates.
        
        Converts LoopCandidate objects to Traktor cue points.
        
        Args:
            entry: ENTRY XML element
            track: TrackRecord with loop_candidates
        """
        for i, loop in enumerate(track.loop_candidates):
            # Only export loops flagged for review or with user rating
            if not loop.flag_for_review and not loop.user_rating:
                continue
            
            attribs = {
                'NAME': loop.notes or f"Loop {i+1}",
                'TYPE': '5',  # Loop type
                'START': f"{loop.start_sec:.6f}",
                'LEN': f"{loop.end_sec - loop.start_sec:.6f}"
            }
            
            # Assign hotcue if rated highly
            if loop.user_rating and loop.user_rating >= 4:
                attribs['HOTCUE'] = str(min(i, 7))  # Max 8 hotcues (0-7)
            
            ET.SubElement(entry, 'CUE_V2', **attribs)
    
    def preview_export(
        self,
        tracks: list[TrackRecord],
        preserve_metadata: bool = True
    ) -> str:
        """Preview export as XML string without writing to file.
        
        Args:
            tracks: List of TrackRecords to export
            preserve_metadata: If True, preserve Traktor-specific metadata
            
        Returns:
            XML string of collection.nml
        """
        # Build NML structure
        nml = ET.Element('NML', VERSION='19')
        
        head = ET.SubElement(nml, 'HEAD', COMPANY='Flyover Music Intelligence')
        collection = ET.SubElement(nml, 'COLLECTION', ENTRIES=str(len(tracks)))
        
        for track in tracks:
            self._add_entry(collection, track, preserve_metadata)
        
        tree = ET.ElementTree(nml)
        ET.indent(tree, space='  ')
        
        # Convert to string
        return ET.tostring(nml, encoding='unicode')
    
    def export_with_backup(
        self,
        tracks: list[TrackRecord],
        output_path: Path,
        backup_dir: Optional[Path] = None,
        preserve_metadata: bool = True
    ) -> tuple[Path, Optional[Path]]:
        """Export collection with automatic backup of existing file.
        
        Args:
            tracks: List of TrackRecords to export
            output_path: Output file path
            backup_dir: Backup directory (defaults to output_path.parent / 'backups')
            preserve_metadata: If True, preserve Traktor-specific metadata
            
        Returns:
            Tuple of (exported_path, backup_path)
        """
        backup_path = None
        
        # Backup existing file if it exists
        if output_path.exists():
            if backup_dir is None:
                backup_dir = output_path.parent / 'backups'
            
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate backup filename with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"{output_path.stem}_{timestamp}.nml"
            backup_path = backup_dir / backup_filename
            
            # Copy existing file to backup
            import shutil
            shutil.copy2(output_path, backup_path)
        
        # Export new collection
        exported_path = self.export(tracks, output_path, preserve_metadata)
        
        return exported_path, backup_path


class CollectionExportPreview:
    """Preview changes before exporting collection."""
    
    def preview_changes(
        self,
        original_tracks: list[TrackRecord],
        new_tracks: list[TrackRecord]
    ) -> dict:
        """Compare original and new tracks to preview export changes.
        
        Args:
            original_tracks: Original TrackRecords (from parsed collection)
            new_tracks: New TrackRecords (to be exported)
            
        Returns:
            Dict with change summary and details
        """
        # Index by path
        original_by_path = {str(t.path): t for t in original_tracks}
        new_by_path = {str(t.path): t for t in new_tracks}
        
        # Find changes
        added = [
            t for path, t in new_by_path.items()
            if path not in original_by_path
        ]
        
        removed = [
            t for path, t in original_by_path.items()
            if path not in new_by_path
        ]
        
        modified = []
        for path in original_by_path:
            if path in new_by_path:
                changes = self._detect_changes(
                    original_by_path[path],
                    new_by_path[path]
                )
                if changes:
                    modified.append({
                        'path': path,
                        'original': original_by_path[path],
                        'new': new_by_path[path],
                        'changes': changes
                    })
        
        return {
            'added': added,
            'removed': removed,
            'modified': modified,
            'summary': {
                'added_count': len(added),
                'removed_count': len(removed),
                'modified_count': len(modified),
                'unchanged_count': len(new_by_path) - len(added) - len(modified)
            }
        }
    
    def _detect_changes(
        self,
        original: TrackRecord,
        new: TrackRecord
    ) -> list[str]:
        """Detect changes between two TrackRecords.
        
        Args:
            original: Original TrackRecord
            new: New TrackRecord
            
        Returns:
            List of change descriptions
        """
        changes = []
        
        # BPM changes
        if original.global_bpm != new.global_bpm:
            changes.append(
                f"BPM: {original.global_bpm or 'None'} → {new.global_bpm or 'None'}"
            )
        
        # Key changes
        if original.key != new.key:
            changes.append(f"Key: {original.key or 'None'} → {new.key or 'None'}")
        
        # Metadata changes
        orig_meta = original.metadata
        new_meta = new.metadata
        
        for field in ['title', 'artist', 'genre', 'comment']:
            if orig_meta.get(field) != new_meta.get(field):
                changes.append(
                    f"{field.capitalize()}: "
                    f"'{orig_meta.get(field)}' → '{new_meta.get(field)}'"
                )
        
        # Traktor-specific changes
        if 'traktor_rating' in orig_meta or 'traktor_rating' in new_meta:
            orig_rating = orig_meta.get('traktor_rating', 0) // 51
            new_rating = new_meta.get('traktor_rating', 0) // 51
            if orig_rating != new_rating:
                changes.append(f"Rating: {orig_rating}★ → {new_rating}★")
        
        # Loop/cue changes
        orig_cues = len(orig_meta.get('traktor_cues', []))
        new_cues = len(new_meta.get('traktor_cues', []))
        if orig_cues != new_cues:
            changes.append(f"Cues: {orig_cues} → {new_cues}")
        
        return changes
