"""Traktor collection.nml XML parser."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import unquote


@dataclass
class TraktorCue:
    """A cue point in Traktor."""
    name: str
    type: int  # 0=cue, 1=fade-in, 2=fade-out, 3=load, 4=grid, 5=loop
    start: float  # Position in seconds
    length: Optional[float] = None  # Length in seconds (for loops)
    hotcue: Optional[int] = None  # Hot cue number (0-7)
    color: Optional[str] = None  # RGB hex color


@dataclass
class TraktorBeatGrid:
    """Beat grid information."""
    bpm: float
    bpm_quality: float  # Confidence (0.0-1.0)
    first_beat_pos: float  # Position of first beat marker (seconds)


@dataclass
class TraktorStripe:
    """Colored stripe/waveform coloring."""
    start: float  # Position in seconds
    length: float  # Length in seconds
    color: str  # RGB hex color


@dataclass
class TraktorTrack:
    """Complete Traktor track entry with all metadata."""
    # File info
    location: Path
    file_size: int
    
    # Audio info
    title: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    genre: Optional[str] = None
    comment: Optional[str] = None
    label: Optional[str] = None
    remix: Optional[str] = None
    key: Optional[str] = None
    
    # Traktor-specific
    rating: int = 0  # 0-255 (displayed as stars 0-5)
    play_count: int = 0
    import_date: Optional[str] = None
    last_played: Optional[str] = None
    release_date: Optional[str] = None
    
    # Analysis
    beat_grid: Optional[TraktorBeatGrid] = None
    cues: list[TraktorCue] = field(default_factory=list)
    stripes: list[TraktorStripe] = field(default_factory=list)
    
    # Waveform colors (for visual display)
    color: Optional[str] = None
    
    def get_rating_stars(self) -> int:
        """Convert Traktor rating (0-255) to stars (0-5)."""
        return min(5, self.rating // 51)


class TraktorCollectionParser:
    """Parser for Traktor collection.nml files.
    
    Traktor stores its collection in an XML file with this structure:
    - NML root element
    - COLLECTION with ENTRY elements (tracks)
    - Each ENTRY has attributes and child elements
    - LOCATION, ALBUM, INFO, TEMPO, CUE_V2, etc.
    
    This parser preserves all metadata for non-destructive operations.
    """
    
    def parse(self, nml_path: Path) -> list[TraktorTrack]:
        """Parse Traktor collection.nml file.
        
        Args:
            nml_path: Path to collection.nml
            
        Returns:
            List of TraktorTrack objects
        """
        tree = ET.parse(str(nml_path))
        root = tree.getroot()
        
        # Find COLLECTION element
        collection = root.find('.//COLLECTION')
        if collection is None:
            raise ValueError("No COLLECTION element found in NML file")
        
        tracks = []
        for entry in collection.findall('ENTRY'):
            track = self._parse_entry(entry)
            if track:
                tracks.append(track)
        
        return tracks
    
    def _parse_entry(self, entry: ET.Element) -> Optional[TraktorTrack]:
        """Parse a single ENTRY element.
        
        Args:
            entry: XML ENTRY element
            
        Returns:
            TraktorTrack or None if parsing fails
        """
        # Get LOCATION
        location_elem = entry.find('LOCATION')
        if location_elem is None:
            return None
        
        # Traktor stores URLs like "file://localhost/path/to/file"
        # or relative paths like "/:Library/:Music/:Track.mp3"
        dir_attr = location_elem.get('DIR')
        file_attr = location_elem.get('FILE')
        volume_attr = location_elem.get('VOLUME')
        
        if not dir_attr or not file_attr:
            return None
        
        # Decode URL encoding
        dir_path = unquote(dir_attr.replace(':', '/'))
        file_name = unquote(file_attr)
        
        # Construct path (volume is typically empty or drive letter on Windows)
        if volume_attr:
            location = Path(volume_attr) / dir_path.lstrip('/') / file_name
        else:
            location = Path(dir_path) / file_name
        
        # Get file size
        file_size = int(location_elem.get('FILESIZE', 0))
        
        # Create track
        track = TraktorTrack(
            location=location,
            file_size=file_size
        )
        
        # Parse ALBUM (contains artist, title, etc.)
        album_elem = entry.find('ALBUM')
        if album_elem is not None:
            track.title = album_elem.get('TITLE')
            track.artist = album_elem.get('ARTIST')
            track.album = album_elem.get('ALBUM')
        
        # Parse INFO
        info_elem = entry.find('INFO')
        if info_elem is not None:
            track.genre = info_elem.get('GENRE')
            track.comment = info_elem.get('COMMENT')
            track.label = info_elem.get('LABEL')
            track.remix = info_elem.get('MIX')
            track.key = info_elem.get('KEY')
            track.color = info_elem.get('COLOR')
            
            # Dates
            track.import_date = info_elem.get('IMPORT_DATE')
            track.last_played = info_elem.get('LAST_PLAYED')
            track.release_date = info_elem.get('RELEASE_DATE')
            
            # Rating and play count
            rating_str = info_elem.get('RANKING')
            if rating_str:
                track.rating = int(rating_str)
            
            playcount_str = info_elem.get('PLAYCOUNT')
            if playcount_str:
                track.play_count = int(playcount_str)
        
        # Parse TEMPO (beat grid)
        tempo_elem = entry.find('TEMPO')
        if tempo_elem is not None:
            bpm_str = tempo_elem.get('BPM')
            bpm_quality_str = tempo_elem.get('BPM_QUALITY')
            
            if bpm_str:
                bpm = float(bpm_str)
                bpm_quality = float(bpm_quality_str) if bpm_quality_str else 1.0
                
                # Get first beat marker
                first_beat = 0.0
                beat_marker = tempo_elem.find('.//POSITION_MARK[@TYPE="0"]')
                if beat_marker is not None:
                    start_str = beat_marker.get('START')
                    if start_str:
                        first_beat = float(start_str)
                
                track.beat_grid = TraktorBeatGrid(
                    bpm=bpm,
                    bpm_quality=bpm_quality,
                    first_beat_pos=first_beat
                )
        
        # Parse cue points (CUE_V2 elements)
        for cue_elem in entry.findall('.//CUE_V2'):
            cue = self._parse_cue(cue_elem)
            if cue:
                track.cues.append(cue)
        
        # Parse waveform stripes (colored sections)
        # Note: Stripes are typically in MUSICAL_KEY element with colored markers
        # This is a simplified parser; full implementation needs color analysis
        
        return track
    
    def _parse_cue(self, cue_elem: ET.Element) -> Optional[TraktorCue]:
        """Parse a CUE_V2 element.
        
        Args:
            cue_elem: XML CUE_V2 element
            
        Returns:
            TraktorCue or None if parsing fails
        """
        name = cue_elem.get('NAME', '')
        type_str = cue_elem.get('TYPE')
        start_str = cue_elem.get('START')
        
        if not type_str or not start_str:
            return None
        
        cue_type = int(type_str)
        start = float(start_str)
        
        # Parse length (for loops)
        length = None
        length_str = cue_elem.get('LEN')
        if length_str:
            length = float(length_str)
        
        # Parse hotcue number
        hotcue = None
        hotcue_str = cue_elem.get('HOTCUE')
        if hotcue_str:
            hotcue = int(hotcue_str)
        
        # Parse color (RGB in decimal, convert to hex)
        color = None
        color_str = cue_elem.get('COLOR')
        if color_str:
            color_int = int(color_str)
            color = f"#{color_int:06X}"
        
        return TraktorCue(
            name=name,
            type=cue_type,
            start=start,
            length=length,
            hotcue=hotcue,
            color=color
        )
    
    def get_collection_stats(self, tracks: list[TraktorTrack]) -> dict:
        """Get statistics about a Traktor collection.
        
        Args:
            tracks: List of TraktorTrack objects
            
        Returns:
            Dict with collection statistics
        """
        total_tracks = len(tracks)
        total_cues = sum(len(t.cues) for t in tracks)
        tracks_with_grid = sum(1 for t in tracks if t.beat_grid)
        tracks_with_rating = sum(1 for t in tracks if t.rating > 0)
        total_play_count = sum(t.play_count for t in tracks)
        
        # Genre distribution
        genres = {}
        for track in tracks:
            if track.genre:
                genres[track.genre] = genres.get(track.genre, 0) + 1
        
        # Key distribution
        keys = {}
        for track in tracks:
            if track.key:
                keys[track.key] = keys.get(track.key, 0) + 1
        
        return {
            'total_tracks': total_tracks,
            'total_cues': total_cues,
            'tracks_with_grid': tracks_with_grid,
            'tracks_with_rating': tracks_with_rating,
            'total_play_count': total_play_count,
            'genres': dict(sorted(genres.items(), key=lambda x: x[1], reverse=True)[:10]),
            'keys': dict(sorted(keys.items(), key=lambda x: x[1], reverse=True)[:10]),
        }


class TraktorCollectionDiff:
    """Compare two Traktor collections and generate diff report."""
    
    def diff(
        self,
        collection_a: list[TraktorTrack],
        collection_b: list[TraktorTrack]
    ) -> dict:
        """Compare two collections and generate diff.
        
        Args:
            collection_a: First collection (baseline)
            collection_b: Second collection (comparison)
            
        Returns:
            Dict with added, removed, and modified tracks
        """
        # Index by location
        tracks_a = {str(t.location): t for t in collection_a}
        tracks_b = {str(t.location): t for t in collection_b}
        
        # Find added and removed tracks
        added = [
            tracks_b[loc] for loc in tracks_b
            if loc not in tracks_a
        ]
        
        removed = [
            tracks_a[loc] for loc in tracks_a
            if loc not in tracks_b
        ]
        
        # Find modified tracks
        modified = []
        for loc in tracks_a:
            if loc in tracks_b:
                track_a = tracks_a[loc]
                track_b = tracks_b[loc]
                
                changes = self._detect_changes(track_a, track_b)
                if changes:
                    modified.append({
                        'location': loc,
                        'track_a': track_a,
                        'track_b': track_b,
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
                'unchanged_count': len(tracks_a) - len(removed) - len(modified)
            }
        }
    
    def _detect_changes(
        self,
        track_a: TraktorTrack,
        track_b: TraktorTrack
    ) -> list[str]:
        """Detect what changed between two versions of the same track.
        
        Args:
            track_a: Original track
            track_b: Modified track
            
        Returns:
            List of change descriptions
        """
        changes = []
        
        # Metadata changes
        if track_a.title != track_b.title:
            changes.append(f"Title: '{track_a.title}' → '{track_b.title}'")
        
        if track_a.artist != track_b.artist:
            changes.append(f"Artist: '{track_a.artist}' → '{track_b.artist}'")
        
        if track_a.rating != track_b.rating:
            changes.append(
                f"Rating: {track_a.get_rating_stars()}★ → {track_b.get_rating_stars()}★"
            )
        
        if track_a.play_count != track_b.play_count:
            changes.append(f"Play count: {track_a.play_count} → {track_b.play_count}")
        
        if track_a.comment != track_b.comment:
            changes.append("Comment changed")
        
        # Cue changes
        if len(track_a.cues) != len(track_b.cues):
            changes.append(f"Cues: {len(track_a.cues)} → {len(track_b.cues)}")
        
        # Beat grid changes
        if track_a.beat_grid and track_b.beat_grid:
            if abs(track_a.beat_grid.bpm - track_b.beat_grid.bpm) > 0.01:
                changes.append(
                    f"BPM: {track_a.beat_grid.bpm:.2f} → {track_b.beat_grid.bpm:.2f}"
                )
        elif bool(track_a.beat_grid) != bool(track_b.beat_grid):
            changes.append("Beat grid added" if track_b.beat_grid else "Beat grid removed")
        
        return changes
