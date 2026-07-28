"""Tests for Traktor collection.nml exporter (Phase 3)."""
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from flyover_music_intelligence.integrations.traktor_exporter import (
    TraktorCollectionExporter,
    CollectionExportPreview
)
from flyover_music_intelligence.integrations import TraktorAdapter
from flyover_music_intelligence.models import TrackRecord, LoopCandidate, TempoPoint


def test_exporter_initialization():
    """Test TraktorCollectionExporter creation."""
    exporter = TraktorCollectionExporter()
    assert exporter is not None


def test_export_simple_collection():
    """Test exporting a simple collection with one track."""
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            global_bpm=128.0,
            key='Am',
            metadata={
                'title': 'Test Track',
                'artist': 'Test Artist',
                'album': 'Test Album',
                'genre': 'House'
            }
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        exporter = TraktorCollectionExporter()
        result = exporter.export(tracks, output_path)
        
        assert result == output_path
        assert output_path.exists()
        
        # Parse and verify
        tree = ET.parse(str(output_path))
        root = tree.getroot()
        
        assert root.tag == 'NML'
        collection = root.find('COLLECTION')
        assert collection is not None
        assert collection.get('ENTRIES') == '1'
        
        entries = collection.findall('ENTRY')
        assert len(entries) == 1


def test_export_preserves_metadata():
    """Test that export preserves all metadata."""
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            global_bpm=130.0,
            key='Cm',
            metadata={
                'title': 'Preserved Track',
                'artist': 'Preserved Artist',
                'genre': 'Techno',
                'comment': 'Test comment',
                'label': 'Test Label',
                'traktor_rating': 204,  # 4 stars
                'traktor_play_count': 25
            }
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        exporter = TraktorCollectionExporter()
        exporter.export(tracks, output_path, preserve_metadata=True)
        
        # Parse and verify
        tree = ET.parse(str(output_path))
        root = tree.getroot()
        
        entry = root.find('.//ENTRY')
        
        # Check ALBUM
        album = entry.find('ALBUM')
        assert album.get('TITLE') == 'Preserved Track'
        assert album.get('ARTIST') == 'Preserved Artist'
        
        # Check INFO
        info = entry.find('INFO')
        assert info.get('GENRE') == 'Techno'
        assert info.get('COMMENT') == 'Test comment'
        assert info.get('LABEL') == 'Test Label'
        assert info.get('KEY') == 'Cm'
        assert info.get('RANKING') == '204'
        assert info.get('PLAYCOUNT') == '25'
        
        # Check TEMPO
        tempo = entry.find('TEMPO')
        assert tempo is not None
        assert float(tempo.get('BPM')) == 130.0


def test_export_with_cues():
    """Test exporting track with cue points."""
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            global_bpm=128.0,
            metadata={
                'title': 'Track with Cues',
                'traktor_cues': [
                    {
                        'name': 'Intro',
                        'type': 0,
                        'start': 0.0,
                        'hotcue': 0
                    },
                    {
                        'name': 'Drop',
                        'type': 0,
                        'start': 64.0,
                        'hotcue': 1,
                        'color': '#FF0000'
                    },
                    {
                        'name': 'Loop',
                        'type': 5,
                        'start': 32.0,
                        'length': 16.0
                    }
                ]
            }
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        exporter = TraktorCollectionExporter()
        exporter.export(tracks, output_path, preserve_metadata=True)
        
        # Parse and verify
        tree = ET.parse(str(output_path))
        root = tree.getroot()
        
        cues = root.findall('.//CUE_V2')
        assert len(cues) == 3
        
        # Check intro cue
        intro_cue = cues[0]
        assert intro_cue.get('NAME') == 'Intro'
        assert intro_cue.get('TYPE') == '0'
        assert float(intro_cue.get('START')) == 0.0
        assert intro_cue.get('HOTCUE') == '0'
        
        # Check drop cue with color
        drop_cue = cues[1]
        assert drop_cue.get('NAME') == 'Drop'
        assert int(drop_cue.get('COLOR')) == 0xFF0000
        
        # Check loop cue
        loop_cue = cues[2]
        assert loop_cue.get('TYPE') == '5'
        assert float(loop_cue.get('LEN')) == 16.0


def test_export_with_loop_candidates():
    """Test exporting track with loop candidates as cues."""
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            global_bpm=128.0,
            loop_candidates=[
                LoopCandidate(
                    start_sec=30.0,
                    end_sec=46.0,
                    beats=16,
                    score=0.85,
                    flag_for_review=True,
                    user_rating=5,
                    notes='Great loop'
                ),
                LoopCandidate(
                    start_sec=60.0,
                    end_sec=68.0,
                    beats=8,
                    score=0.72,
                    flag_for_review=False  # Should not be exported
                )
            ],
            metadata={'title': 'Track with Loops'}
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        exporter = TraktorCollectionExporter()
        exporter.export(tracks, output_path, preserve_metadata=False)
        
        # Parse and verify
        tree = ET.parse(str(output_path))
        root = tree.getroot()
        
        cues = root.findall('.//CUE_V2')
        # Only the flagged loop should be exported
        assert len(cues) == 1
        
        loop_cue = cues[0]
        assert loop_cue.get('NAME') == 'Great loop'
        assert loop_cue.get('TYPE') == '5'  # Loop type
        assert float(loop_cue.get('START')) == 30.0
        assert float(loop_cue.get('LEN')) == 16.0
        assert loop_cue.get('HOTCUE') == '0'  # High rating = hotcue


def test_export_multiple_tracks():
    """Test exporting collection with multiple tracks."""
    tracks = [
        TrackRecord(
            path=Path(f'/music/track{i}.mp3'),
            size=5000000 + i * 100000,
            modified=1000.0,
            global_bpm=120.0 + i * 5,
            metadata={'title': f'Track {i}', 'artist': f'Artist {i}'}
        )
        for i in range(1, 4)
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        exporter = TraktorCollectionExporter()
        exporter.export(tracks, output_path)
        
        # Parse and verify
        tree = ET.parse(str(output_path))
        root = tree.getroot()
        
        collection = root.find('COLLECTION')
        assert collection.get('ENTRIES') == '3'
        
        entries = collection.findall('ENTRY')
        assert len(entries) == 3


def test_preview_export():
    """Test preview export without writing file."""
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            global_bpm=128.0,
            metadata={'title': 'Preview Track', 'artist': 'Preview Artist'}
        )
    ]
    
    exporter = TraktorCollectionExporter()
    xml_string = exporter.preview_export(tracks)
    
    assert xml_string is not None
    assert '<NML' in xml_string
    assert '<COLLECTION' in xml_string
    assert 'Preview Track' in xml_string
    assert 'Preview Artist' in xml_string


def test_export_with_backup():
    """Test export with automatic backup."""
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            metadata={'title': 'Track 1'}
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        # Create initial file
        exporter = TraktorCollectionExporter()
        exporter.export(tracks, output_path)
        
        # Export again with backup
        tracks[0].metadata['title'] = 'Track 1 Updated'
        exported_path, backup_path = exporter.export_with_backup(tracks, output_path)
        
        assert exported_path == output_path
        assert backup_path is not None
        assert backup_path.exists()
        assert backup_path.parent.name == 'backups'
        
        # Verify both files exist
        assert output_path.exists()


def test_export_creates_parent_directory():
    """Test that export creates parent directory if needed."""
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            metadata={'title': 'Track 1'}
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'subdir' / 'collection.nml'
        
        assert not output_path.parent.exists()
        
        exporter = TraktorCollectionExporter()
        exporter.export(tracks, output_path)
        
        assert output_path.parent.exists()
        assert output_path.exists()


def test_preview_changes_added_tracks():
    """Test preview changes detects added tracks."""
    original = [
        TrackRecord(path=Path('/music/track1.mp3'), size=1000, modified=1000.0)
    ]
    
    new = [
        TrackRecord(path=Path('/music/track1.mp3'), size=1000, modified=1000.0),
        TrackRecord(path=Path('/music/track2.mp3'), size=2000, modified=2000.0,
                   metadata={'title': 'New Track'})
    ]
    
    previewer = CollectionExportPreview()
    changes = previewer.preview_changes(original, new)
    
    assert changes['summary']['added_count'] == 1
    assert len(changes['added']) == 1
    assert changes['added'][0].metadata.get('title') == 'New Track'


def test_preview_changes_removed_tracks():
    """Test preview changes detects removed tracks."""
    original = [
        TrackRecord(path=Path('/music/track1.mp3'), size=1000, modified=1000.0),
        TrackRecord(path=Path('/music/track2.mp3'), size=2000, modified=2000.0)
    ]
    
    new = [
        TrackRecord(path=Path('/music/track1.mp3'), size=1000, modified=1000.0)
    ]
    
    previewer = CollectionExportPreview()
    changes = previewer.preview_changes(original, new)
    
    assert changes['summary']['removed_count'] == 1
    assert len(changes['removed']) == 1


def test_preview_changes_modified_tracks():
    """Test preview changes detects modified tracks."""
    original = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=1000,
            modified=1000.0,
            global_bpm=128.0,
            key='Am',
            metadata={
                'title': 'Original Title',
                'artist': 'Original Artist',
                'traktor_rating': 102  # 2 stars
            }
        )
    ]
    
    new = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=1000,
            modified=1000.0,
            global_bpm=130.0,
            key='Cm',
            metadata={
                'title': 'Updated Title',
                'artist': 'Updated Artist',
                'traktor_rating': 204  # 4 stars
            }
        )
    ]
    
    previewer = CollectionExportPreview()
    changes = previewer.preview_changes(original, new)
    
    assert changes['summary']['modified_count'] == 1
    assert len(changes['modified']) == 1
    
    mod = changes['modified'][0]
    assert len(mod['changes']) > 0
    
    changes_text = ' '.join(mod['changes'])
    assert 'BPM' in changes_text
    assert 'Key' in changes_text
    assert 'Title' in changes_text
    assert 'Rating' in changes_text


def test_adapter_export_integration():
    """Test TraktorAdapter export integration."""
    adapter = TraktorAdapter()
    
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            global_bpm=128.0,
            metadata={'title': 'Integration Test', 'artist': 'Test Artist'}
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        result = adapter.export_collection(tracks, output_path)
        
        assert result == output_path
        assert output_path.exists()


def test_adapter_preview_integration():
    """Test TraktorAdapter preview integration."""
    adapter = TraktorAdapter()
    
    tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            metadata={'title': 'Preview Test'}
        )
    ]
    
    xml_string = adapter.preview_export(tracks)
    
    assert xml_string is not None
    assert 'Preview Test' in xml_string


def test_round_trip_export_and_parse():
    """Test round-trip: export then parse gives same data."""
    original_tracks = [
        TrackRecord(
            path=Path('/music/track1.mp3'),
            size=5000000,
            modified=1000.0,
            global_bpm=128.0,
            key='Am',
            metadata={
                'title': 'Round Trip Test',
                'artist': 'Test Artist',
                'genre': 'House',
                'traktor_rating': 204,
                'traktor_play_count': 10,
                'traktor_cues': [
                    {'name': 'Cue 1', 'type': 0, 'start': 0.0, 'hotcue': 0}
                ]
            }
        )
    ]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'collection.nml'
        
        adapter = TraktorAdapter()
        
        # Export
        adapter.export_collection(original_tracks, output_path, preserve_metadata=True)
        
        # Parse back
        parsed_tracks = adapter.parse_collection(output_path)
        
        assert len(parsed_tracks) == 1
        
        parsed = parsed_tracks[0]
        original = original_tracks[0]
        
        # Verify key fields preserved
        assert parsed.global_bpm == original.global_bpm
        assert parsed.key == original.key
        assert parsed.metadata['title'] == original.metadata['title']
        assert parsed.metadata['artist'] == original.metadata['artist']
        assert parsed.metadata['traktor_rating'] == original.metadata['traktor_rating']
        assert len(parsed.metadata['traktor_cues']) == 1
