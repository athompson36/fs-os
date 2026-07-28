"""Tests for Traktor collection.nml parser (Phase 3)."""
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from flyover_music_intelligence.integrations.traktor_parser import (
    TraktorCollectionParser,
    TraktorCollectionDiff,
    TraktorTrack,
    TraktorCue,
    TraktorBeatGrid
)


def create_test_nml(tracks_data: list[dict]) -> Path:
    """Create a test collection.nml file.
    
    Args:
        tracks_data: List of track data dicts
        
    Returns:
        Path to temporary NML file
    """
    # Create NML structure
    nml = ET.Element('NML', VERSION='19')
    collection = ET.SubElement(nml, 'COLLECTION', ENTRIES=str(len(tracks_data)))
    
    for track_data in tracks_data:
        entry = ET.SubElement(collection, 'ENTRY', MODIFIED_DATE='2026/7/28', MODIFIED_TIME='74000')
        
        # LOCATION
        location = ET.SubElement(
            entry,
            'LOCATION',
            DIR=track_data.get('dir', '/:Music/:'),
            FILE=track_data.get('file', 'test.mp3'),
            VOLUME='',
            VOLUMEID='',
            FILESIZE=str(track_data.get('filesize', 5000000))
        )
        
        # ALBUM
        album = ET.SubElement(
            entry,
            'ALBUM',
            TITLE=track_data.get('title', 'Test Track'),
            ARTIST=track_data.get('artist', 'Test Artist')
        )
        if 'album' in track_data:
            album.set('ALBUM', track_data['album'])
        
        # INFO
        info = ET.SubElement(entry, 'INFO')
        if 'genre' in track_data:
            info.set('GENRE', track_data['genre'])
        if 'comment' in track_data:
            info.set('COMMENT', track_data['comment'])
        if 'key' in track_data:
            info.set('KEY', track_data['key'])
        if 'rating' in track_data:
            info.set('RANKING', str(track_data['rating']))
        if 'playcount' in track_data:
            info.set('PLAYCOUNT', str(track_data['playcount']))
        
        # TEMPO
        if 'bpm' in track_data:
            tempo = ET.SubElement(
                entry,
                'TEMPO',
                BPM=str(track_data['bpm']),
                BPM_QUALITY=str(track_data.get('bpm_quality', 1.0))
            )
            
            # Add beat marker
            if 'first_beat' in track_data:
                ET.SubElement(
                    tempo,
                    'POSITION_MARK',
                    TYPE='0',
                    START=str(track_data['first_beat'])
                )
        
        # CUES
        for cue_data in track_data.get('cues', []):
            cue = ET.SubElement(
                entry,
                'CUE_V2',
                NAME=cue_data.get('name', ''),
                TYPE=str(cue_data.get('type', 0)),
                START=str(cue_data.get('start', 0.0))
            )
            if 'length' in cue_data:
                cue.set('LEN', str(cue_data['length']))
            if 'hotcue' in cue_data:
                cue.set('HOTCUE', str(cue_data['hotcue']))
    
    # Write to temp file
    tree = ET.ElementTree(nml)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.nml', delete=False, encoding='utf-8') as f:
        tree.write(f.name, encoding='unicode', xml_declaration=True)
        return Path(f.name)


def test_parser_initialization():
    """Test TraktorCollectionParser creation."""
    parser = TraktorCollectionParser()
    assert parser is not None


def test_parse_simple_collection():
    """Test parsing a simple collection with one track."""
    tracks_data = [
        {
            'dir': '/:Music/:',
            'file': 'track1.mp3',
            'filesize': 5000000,
            'title': 'Test Track',
            'artist': 'Test Artist',
            'album': 'Test Album',
            'genre': 'House',
            'bpm': 128.0,
            'key': 'Am'
        }
    ]
    
    nml_path = create_test_nml(tracks_data)
    
    try:
        parser = TraktorCollectionParser()
        tracks = parser.parse(nml_path)
        
        assert len(tracks) == 1
        track = tracks[0]
        
        assert track.title == 'Test Track'
        assert track.artist == 'Test Artist'
        assert track.album == 'Test Album'
        assert track.genre == 'House'
        assert track.key == 'Am'
        assert track.file_size == 5000000
        
        assert track.beat_grid is not None
        assert track.beat_grid.bpm == 128.0
    
    finally:
        nml_path.unlink()


def test_parse_track_with_cues():
    """Test parsing track with cue points."""
    tracks_data = [
        {
            'title': 'Track with Cues',
            'artist': 'Artist',
            'bpm': 130.0,
            'cues': [
                {'name': 'Intro', 'type': 0, 'start': 0.0, 'hotcue': 0},
                {'name': 'Drop', 'type': 0, 'start': 64.0, 'hotcue': 1},
                {'name': 'Loop', 'type': 5, 'start': 32.0, 'length': 16.0}
            ]
        }
    ]
    
    nml_path = create_test_nml(tracks_data)
    
    try:
        parser = TraktorCollectionParser()
        tracks = parser.parse(nml_path)
        
        assert len(tracks) == 1
        track = tracks[0]
        
        assert len(track.cues) == 3
        
        # Check intro cue
        intro_cue = track.cues[0]
        assert intro_cue.name == 'Intro'
        assert intro_cue.type == 0
        assert intro_cue.start == 0.0
        assert intro_cue.hotcue == 0
        
        # Check loop cue
        loop_cue = track.cues[2]
        assert loop_cue.name == 'Loop'
        assert loop_cue.type == 5
        assert loop_cue.length == 16.0
    
    finally:
        nml_path.unlink()


def test_parse_track_with_rating_and_playcount():
    """Test parsing track with rating and play count."""
    tracks_data = [
        {
            'title': 'Popular Track',
            'artist': 'Artist',
            'rating': 204,  # 4 stars (204/51 = 4)
            'playcount': 25
        }
    ]
    
    nml_path = create_test_nml(tracks_data)
    
    try:
        parser = TraktorCollectionParser()
        tracks = parser.parse(nml_path)
        
        assert len(tracks) == 1
        track = tracks[0]
        
        assert track.rating == 204
        assert track.get_rating_stars() == 4
        assert track.play_count == 25
    
    finally:
        nml_path.unlink()


def test_parse_multiple_tracks():
    """Test parsing collection with multiple tracks."""
    tracks_data = [
        {'title': 'Track 1', 'artist': 'Artist A', 'bpm': 120.0},
        {'title': 'Track 2', 'artist': 'Artist B', 'bpm': 128.0},
        {'title': 'Track 3', 'artist': 'Artist C', 'bpm': 140.0}
    ]
    
    nml_path = create_test_nml(tracks_data)
    
    try:
        parser = TraktorCollectionParser()
        tracks = parser.parse(nml_path)
        
        assert len(tracks) == 3
        assert tracks[0].title == 'Track 1'
        assert tracks[1].title == 'Track 2'
        assert tracks[2].title == 'Track 3'
    
    finally:
        nml_path.unlink()


def test_get_collection_stats():
    """Test collection statistics generation."""
    tracks_data = [
        {'title': 'T1', 'artist': 'A1', 'genre': 'House', 'key': 'Am', 'rating': 204, 'playcount': 10, 'bpm': 128.0},
        {'title': 'T2', 'artist': 'A2', 'genre': 'House', 'key': 'Cm', 'rating': 0, 'playcount': 5, 'bpm': 130.0},
        {'title': 'T3', 'artist': 'A3', 'genre': 'Techno', 'key': 'Am', 'rating': 153, 'playcount': 2, 'bpm': 135.0, 
         'cues': [{'name': 'C1', 'type': 0, 'start': 0.0}]}
    ]
    
    nml_path = create_test_nml(tracks_data)
    
    try:
        parser = TraktorCollectionParser()
        tracks = parser.parse(nml_path)
        
        stats = parser.get_collection_stats(tracks)
        
        assert stats['total_tracks'] == 3
        assert stats['total_cues'] == 1
        assert stats['tracks_with_grid'] == 3
        assert stats['tracks_with_rating'] == 2
        assert stats['total_play_count'] == 17
        
        assert 'House' in stats['genres']
        assert stats['genres']['House'] == 2
        
        assert 'Am' in stats['keys']
        assert stats['keys']['Am'] == 2
    
    finally:
        nml_path.unlink()


def test_collection_diff_added_tracks():
    """Test diff detection of added tracks."""
    tracks_a = [
        TraktorTrack(location=Path('/music/track1.mp3'), file_size=1000, title='Track 1')
    ]
    
    tracks_b = [
        TraktorTrack(location=Path('/music/track1.mp3'), file_size=1000, title='Track 1'),
        TraktorTrack(location=Path('/music/track2.mp3'), file_size=2000, title='Track 2')
    ]
    
    differ = TraktorCollectionDiff()
    diff = differ.diff(tracks_a, tracks_b)
    
    assert diff['summary']['added_count'] == 1
    assert diff['summary']['removed_count'] == 0
    assert diff['summary']['modified_count'] == 0
    assert len(diff['added']) == 1
    assert diff['added'][0].title == 'Track 2'


def test_collection_diff_removed_tracks():
    """Test diff detection of removed tracks."""
    tracks_a = [
        TraktorTrack(location=Path('/music/track1.mp3'), file_size=1000, title='Track 1'),
        TraktorTrack(location=Path('/music/track2.mp3'), file_size=2000, title='Track 2')
    ]
    
    tracks_b = [
        TraktorTrack(location=Path('/music/track1.mp3'), file_size=1000, title='Track 1')
    ]
    
    differ = TraktorCollectionDiff()
    diff = differ.diff(tracks_a, tracks_b)
    
    assert diff['summary']['added_count'] == 0
    assert diff['summary']['removed_count'] == 1
    assert diff['summary']['modified_count'] == 0
    assert len(diff['removed']) == 1
    assert diff['removed'][0].title == 'Track 2'


def test_collection_diff_modified_tracks():
    """Test diff detection of modified track metadata."""
    tracks_a = [
        TraktorTrack(
            location=Path('/music/track1.mp3'),
            file_size=1000,
            title='Track 1',
            rating=102,  # 2 stars
            play_count=5,
            beat_grid=TraktorBeatGrid(bpm=128.0, bpm_quality=1.0, first_beat_pos=0.0)
        )
    ]
    
    tracks_b = [
        TraktorTrack(
            location=Path('/music/track1.mp3'),
            file_size=1000,
            title='Track 1 Updated',
            rating=204,  # 4 stars
            play_count=10,
            beat_grid=TraktorBeatGrid(bpm=130.0, bpm_quality=1.0, first_beat_pos=0.0)
        )
    ]
    
    differ = TraktorCollectionDiff()
    diff = differ.diff(tracks_a, tracks_b)
    
    assert diff['summary']['added_count'] == 0
    assert diff['summary']['removed_count'] == 0
    assert diff['summary']['modified_count'] == 1
    
    modified = diff['modified'][0]
    assert len(modified['changes']) > 0
    
    # Check for specific changes
    changes_text = ' '.join(modified['changes'])
    assert 'Title' in changes_text
    assert 'Rating' in changes_text
    assert 'Play count' in changes_text
    assert 'BPM' in changes_text


def test_collection_diff_cue_changes():
    """Test diff detection of cue point changes."""
    tracks_a = [
        TraktorTrack(
            location=Path('/music/track1.mp3'),
            file_size=1000,
            cues=[TraktorCue(name='Cue 1', type=0, start=0.0)]
        )
    ]
    
    tracks_b = [
        TraktorTrack(
            location=Path('/music/track1.mp3'),
            file_size=1000,
            cues=[
                TraktorCue(name='Cue 1', type=0, start=0.0),
                TraktorCue(name='Cue 2', type=0, start=32.0)
            ]
        )
    ]
    
    differ = TraktorCollectionDiff()
    diff = differ.diff(tracks_a, tracks_b)
    
    assert diff['summary']['modified_count'] == 1
    
    modified = diff['modified'][0]
    cue_change = next((c for c in modified['changes'] if 'Cues' in c), None)
    assert cue_change is not None
    assert '1 → 2' in cue_change


def test_rating_stars_conversion():
    """Test Traktor rating to stars conversion."""
    track = TraktorTrack(location=Path('/test.mp3'), file_size=1000)
    
    # 0 stars
    track.rating = 0
    assert track.get_rating_stars() == 0
    
    # 1 star (51)
    track.rating = 51
    assert track.get_rating_stars() == 1
    
    # 3 stars (153)
    track.rating = 153
    assert track.get_rating_stars() == 3
    
    # 5 stars (255)
    track.rating = 255
    assert track.get_rating_stars() == 5
