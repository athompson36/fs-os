"""Tests for Remix Deck and Sample Pack builder."""
import pytest
from pathlib import Path

from flyover_music_intelligence.models.records import TrackRecord, LoopCandidate
from flyover_music_intelligence.remix.builder import (
    RemixCell, RemixSlot, RemixDeckBuilder, SamplePackBuilder,
    build_remix_deck_from_track, build_sample_pack_from_catalog
)


@pytest.fixture
def sample_track():
    """Create sample track with loop candidates."""
    track = TrackRecord(
        path=Path("test-track.wav"),
        title="Test Track",
        artist="Test Artist",
        global_bpm=128.0,
        key="Am",
        energy=0.7
    )
    
    # Add loop candidates
    track.loop_candidates = [
        LoopCandidate(start_time=10.0, end_time=14.0, confidence=0.9, energy=0.6),
        LoopCandidate(start_time=20.0, end_time=24.0, confidence=0.85, energy=0.8),
        LoopCandidate(start_time=30.0, end_time=34.0, confidence=0.95, energy=0.5),
    ]
    
    return track


def test_remix_cell_creation():
    """Test RemixCell creation."""
    cell = RemixCell(
        name="Test Loop",
        audio_path=Path("test.wav"),
        start_time=10.0,
        end_time=14.0,
        bpm=128.0,
        key="Am",
        color=3
    )
    
    assert cell.name == "Test Loop"
    assert cell.duration == 4.0
    assert cell.bpm == 128.0


def test_remix_cell_duration():
    """Test RemixCell duration calculation."""
    cell = RemixCell(
        name="Loop",
        audio_path=Path("test.wav"),
        start_time=5.0,
        end_time=13.0,
        bpm=120.0
    )
    
    assert cell.duration == 8.0


def test_remix_cell_bars_calculation():
    """Test RemixCell bars calculation."""
    cell = RemixCell(
        name="Loop",
        audio_path=Path("test.wav"),
        start_time=0.0,
        end_time=4.0,  # 4 seconds
        bpm=120.0  # 120 BPM = 2 beats per second, 4 beats = 1 bar
    )
    
    # 4 seconds at 120 BPM = 8 beats = 2 bars
    assert cell.bars == pytest.approx(2.0)


def test_remix_cell_from_loop_candidate(sample_track):
    """Test creating RemixCell from LoopCandidate."""
    candidate = sample_track.loop_candidates[0]
    
    cell = RemixCell.from_loop_candidate(candidate, sample_track)
    
    assert cell.audio_path == sample_track.path
    assert cell.start_time == candidate.start_time
    assert cell.end_time == candidate.end_time
    assert cell.bpm == sample_track.global_bpm
    assert cell.key == sample_track.key


def test_remix_cell_energy_to_color():
    """Test energy to color mapping."""
    # Low energy -> Blue (0)
    assert RemixCell._energy_to_color(0.1) == 0
    
    # Mid energy -> Pink/Red (2-3)
    assert RemixCell._energy_to_color(0.5) == 3  # Falls in 0.5-0.65 range = Red (3)
    
    # High energy -> Green (6)
    assert RemixCell._energy_to_color(0.9) == 6


def test_remix_slot_creation():
    """Test RemixSlot creation."""
    slot = RemixSlot(slot_number=5)
    
    assert slot.slot_number == 5
    assert slot.is_empty
    assert not slot.is_full
    assert len(slot.cells) == 0


def test_remix_slot_add_cell():
    """Test adding cells to RemixSlot."""
    slot = RemixSlot(slot_number=0)
    
    cell1 = RemixCell("Cell 1", Path("test.wav"), 0, 4, 120.0)
    cell2 = RemixCell("Cell 2", Path("test.wav"), 4, 8, 120.0)
    
    assert slot.add_cell(cell1)
    assert len(slot.cells) == 1
    
    assert slot.add_cell(cell2)
    assert len(slot.cells) == 2


def test_remix_slot_full():
    """Test RemixSlot capacity limit (4 cells)."""
    slot = RemixSlot(slot_number=0)
    
    for i in range(4):
        cell = RemixCell(f"Cell {i}", Path("test.wav"), i*4, (i+1)*4, 120.0)
        assert slot.add_cell(cell)
    
    assert slot.is_full
    assert len(slot.cells) == 4
    
    # Try to add 5th cell
    cell5 = RemixCell("Cell 5", Path("test.wav"), 16, 20, 120.0)
    assert not slot.add_cell(cell5)
    assert len(slot.cells) == 4


def test_remix_deck_builder_initialization():
    """Test RemixDeckBuilder initialization."""
    deck = RemixDeckBuilder(name="Test Deck")
    
    assert deck.name == "Test Deck"
    assert len(deck.slots) == 16
    assert deck.get_cell_count() == 0


def test_remix_deck_add_cell():
    """Test adding cell to RemixDeckBuilder."""
    deck = RemixDeckBuilder()
    
    cell = RemixCell("Test", Path("test.wav"), 0, 4, 120.0)
    
    assert deck.add_cell(cell)
    assert deck.get_cell_count() == 1


def test_remix_deck_add_cell_specific_slot():
    """Test adding cell to specific slot."""
    deck = RemixDeckBuilder()
    
    cell = RemixCell("Test", Path("test.wav"), 0, 4, 120.0)
    
    assert deck.add_cell(cell, slot_number=5)
    assert len(deck.slots[5].cells) == 1
    assert deck.slots[0].is_empty


def test_remix_deck_add_loop_candidate(sample_track):
    """Test adding loop candidate to deck."""
    deck = RemixDeckBuilder()
    
    candidate = sample_track.loop_candidates[0]
    assert deck.add_loop_candidate(candidate, sample_track)
    
    assert deck.get_cell_count() == 1


def test_remix_deck_auto_assign_slots():
    """Test automatic slot assignment."""
    deck = RemixDeckBuilder()
    
    # Add 10 cells, should spread across slots
    for i in range(10):
        cell = RemixCell(f"Cell {i}", Path("test.wav"), i*4, (i+1)*4, 120.0)
        assert deck.add_cell(cell)
    
    assert deck.get_cell_count() == 10
    
    # Check cells were distributed
    used_slots = sum(1 for slot in deck.slots if not slot.is_empty)
    assert used_slots >= 3  # Should use at least 3 slots


def test_remix_deck_arrange_by_energy(sample_track):
    """Test arranging cells by energy."""
    deck = RemixDeckBuilder()
    
    # Add all loop candidates
    for candidate in sample_track.loop_candidates:
        deck.add_loop_candidate(candidate, sample_track)
    
    # Arrange by energy
    deck.arrange_by_energy()
    
    # Verify cells are sorted by color (energy proxy)
    all_cells = []
    for slot in deck.slots:
        all_cells.extend(slot.cells)
    
    colors = [cell.color for cell in all_cells]
    assert colors == sorted(colors)


def test_remix_deck_arrange_by_bpm():
    """Test arranging cells by BPM."""
    deck = RemixDeckBuilder()
    
    # Add cells with different BPMs
    bpms = [140, 120, 130, 100]
    for i, bpm in enumerate(bpms):
        cell = RemixCell(f"Cell {i}", Path("test.wav"), i*4, (i+1)*4, float(bpm))
        deck.add_cell(cell)
    
    # Arrange by BPM
    deck.arrange_by_bpm()
    
    # Verify sorted
    all_cells = []
    for slot in deck.slots:
        all_cells.extend(slot.cells)
    
    bpm_values = [cell.bpm for cell in all_cells]
    assert bpm_values == sorted(bpm_values)


def test_remix_deck_slot_usage():
    """Test slot usage statistics."""
    deck = RemixDeckBuilder()
    
    # Add 10 cells
    for i in range(10):
        cell = RemixCell(f"Cell {i}", Path("test.wav"), i*4, (i+1)*4, 120.0)
        deck.add_cell(cell)
    
    stats = deck.get_slot_usage()
    
    assert stats['total_cells'] == 10
    assert stats['capacity'] == 64
    assert stats['utilization'] == pytest.approx(10/64)
    assert stats['used'] > 0
    assert stats['empty'] < 16


def test_sample_pack_builder_initialization():
    """Test SamplePackBuilder initialization."""
    pack = SamplePackBuilder(name="Test Pack", description="Test description")
    
    assert pack.name == "Test Pack"
    assert pack.description == "Test description"
    assert len(pack.decks) == 0


def test_sample_pack_add_deck():
    """Test adding deck to sample pack."""
    pack = SamplePackBuilder(name="Pack")
    deck = RemixDeckBuilder(name="Deck 1")
    
    index = pack.add_deck(deck)
    
    assert index == 0
    assert len(pack.decks) == 1


def test_sample_pack_create_deck():
    """Test creating deck in sample pack."""
    pack = SamplePackBuilder(name="Pack")
    
    deck = pack.create_deck("New Deck")
    
    assert deck.name == "New Deck"
    assert len(pack.decks) == 1


def test_sample_pack_organize_by_key():
    """Test organizing loop candidates by key."""
    pack = SamplePackBuilder(name="Pack")
    
    # Create tracks with different keys
    tracks = [
        TrackRecord(path=Path(f"track{i}.wav"), title=f"Track {i}", key=key, global_bpm=120.0)
        for i, key in enumerate(["Am", "Cm", "Am", "Dm"])
    ]
    
    # Add loop candidates
    for track in tracks:
        track.loop_candidates = [
            LoopCandidate(start_time=10.0, end_time=14.0, confidence=0.9, energy=0.6)
        ]
    
    pack.organize_by_key(tracks)
    
    # Should create decks for Am, Cm, Dm
    assert len(pack.decks) >= 3
    
    # Check deck names contain keys
    deck_names = [deck.name for deck in pack.decks]
    assert any("Am" in name for name in deck_names)
    assert any("Cm" in name for name in deck_names)


def test_sample_pack_organize_by_energy():
    """Test organizing loop candidates by energy."""
    pack = SamplePackBuilder(name="Pack")
    
    # Create tracks with loop candidates at different energy levels
    tracks = []
    energies = [0.2, 0.5, 0.8, 0.3, 0.9]
    
    for i, energy in enumerate(energies):
        track = TrackRecord(path=Path(f"track{i}.wav"), title=f"Track {i}", global_bpm=120.0)
        track.loop_candidates = [
            LoopCandidate(start_time=10.0, end_time=14.0, confidence=0.9, energy=energy)
        ]
        tracks.append(track)
    
    pack.organize_by_energy(tracks, bins=3)
    
    # Should create 3 energy bins
    assert len(pack.decks) == 3


def test_sample_pack_organize_by_bars():
    """Test organizing loop candidates by length (bars)."""
    pack = SamplePackBuilder(name="Pack")
    
    # Create tracks with different loop lengths
    tracks = []
    durations = [1.0, 2.0, 4.0, 8.0, 10.0]  # Different durations in seconds
    
    for i, duration in enumerate(durations):
        track = TrackRecord(path=Path(f"track{i}.wav"), title=f"Track {i}", global_bpm=120.0)
        track.loop_candidates = [
            LoopCandidate(start_time=0.0, end_time=duration, confidence=0.9, energy=0.6)
        ]
        tracks.append(track)
    
    pack.organize_by_bars(tracks)
    
    # Should create 4 categories
    assert len(pack.decks) == 4


def test_sample_pack_statistics():
    """Test sample pack statistics."""
    pack = SamplePackBuilder(name="Pack")
    
    # Create decks with cells
    deck1 = pack.create_deck("Deck 1")
    deck2 = pack.create_deck("Deck 2")
    
    for i in range(5):
        cell = RemixCell(f"Cell {i}", Path("test.wav"), i*4, (i+1)*4, 120.0)
        deck1.add_cell(cell)
    
    for i in range(10):
        cell = RemixCell(f"Cell {i}", Path("test.wav"), i*4, (i+1)*4, 120.0)
        deck2.add_cell(cell)
    
    stats = pack.get_pack_statistics()
    
    assert stats['name'] == "Pack"
    assert stats['decks'] == 2
    assert stats['total_cells'] == 15
    assert stats['total_capacity'] == 128  # 2 decks * 64 cells
    assert len(stats['deck_stats']) == 2


def test_build_remix_deck_from_track(sample_track):
    """Test convenience function for building deck from track."""
    deck = build_remix_deck_from_track(sample_track, arrange_by='energy')
    
    assert deck.name == "Test Track Loops"
    assert deck.get_cell_count() == len(sample_track.loop_candidates)


def test_build_remix_deck_arrange_by_time(sample_track):
    """Test building deck with time arrangement (original order)."""
    deck = build_remix_deck_from_track(sample_track, arrange_by='time')
    
    # Should preserve original order
    all_cells = []
    for slot in deck.slots:
        all_cells.extend(slot.cells)
    
    start_times = [cell.start_time for cell in all_cells]
    assert start_times == sorted(start_times)


def test_build_sample_pack_from_catalog():
    """Test convenience function for building sample pack."""
    tracks = [
        TrackRecord(path=Path(f"track{i}.wav"), title=f"Track {i}", key="Am", global_bpm=120.0)
        for i in range(3)
    ]
    
    # Add loop candidates
    for track in tracks:
        track.loop_candidates = [
            LoopCandidate(start_time=10.0, end_time=14.0, confidence=0.9, energy=0.6)
        ]
    
    pack = build_sample_pack_from_catalog(tracks, "Test Pack", organization='key')
    
    assert pack.name == "Test Pack"
    assert len(pack.decks) > 0


def test_remix_cell_sync_and_gate_modes():
    """Test RemixCell playback modes."""
    cell = RemixCell(
        name="Loop",
        audio_path=Path("test.wav"),
        start_time=0.0,
        end_time=4.0,
        bpm=120.0,
        one_shot=True,
        gate=True,
        sync=False
    )
    
    assert cell.one_shot is True
    assert cell.gate is True
    assert cell.sync is False


def test_remix_slot_volume_and_filter():
    """Test RemixSlot volume and filter settings."""
    slot = RemixSlot(slot_number=0, volume=0.5, filter=-0.3)
    
    assert slot.volume == 0.5
    assert slot.filter == -0.3
    assert slot.muted is False


def test_empty_track_no_loops():
    """Test handling track with no loop candidates."""
    track = TrackRecord(path=Path("empty.wav"), title="Empty", global_bpm=120.0)
    
    deck = build_remix_deck_from_track(track)
    
    assert deck.get_cell_count() == 0


def test_large_sample_pack():
    """Test creating large sample pack with many tracks."""
    tracks = []
    for i in range(50):
        track = TrackRecord(
            path=Path(f"track{i}.wav"),
            title=f"Track {i}",
            key=["Am", "Cm", "Dm", "Em"][i % 4],
            global_bpm=120.0 + (i % 20)
        )
        track.loop_candidates = [
            LoopCandidate(start_time=10.0, end_time=14.0, confidence=0.9, energy=0.5 + (i % 5) * 0.1)
        ]
        tracks.append(track)
    
    pack = build_sample_pack_from_catalog(tracks, "Large Pack", organization='key')
    
    assert len(pack.decks) == 4  # 4 different keys
    assert pack.get_pack_statistics()['total_cells'] == 50
