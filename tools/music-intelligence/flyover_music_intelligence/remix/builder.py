"""Remix Deck and Sample Pack builder for Traktor.

This module provides tools for creating Traktor Remix Sets from loop candidates,
organizing samples into remix decks, and building complete sample packs.

Key Features:
- Convert loop candidates to remix cells
- Organize cells into remix slots (4 cells per slot)
- Build complete remix decks (64 cells = 16 slots)
- Sample pack creation with metadata
- Auto-arrangement by energy, key, or BPM
- Export to Traktor-compatible format
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Literal
from collections import defaultdict

from ..models.records import TrackRecord, LoopCandidate


@dataclass
class RemixCell:
    """Single cell in a Remix Deck (one sample/loop).
    
    Attributes:
        name: Cell display name
        audio_path: Path to audio file
        start_time: Loop start time (seconds)
        end_time: Loop end time (seconds)
        bpm: Tempo in BPM
        key: Musical key
        color: Cell color (0-7)
        one_shot: If True, plays once; if False, loops
        gate: If True, plays while held
        sync: If True, syncs to master tempo
    """
    name: str
    audio_path: Path
    start_time: float
    end_time: float
    bpm: float
    key: str = ""
    color: int = 0
    one_shot: bool = False
    gate: bool = False
    sync: bool = True
    
    @property
    def duration(self) -> float:
        """Get loop duration in seconds."""
        return self.end_time - self.start_time
    
    @property
    def bars(self) -> float:
        """Estimate number of musical bars (assumes 4/4 time)."""
        if self.bpm == 0:
            return 0
        return (self.duration / 60.0) * self.bpm / 4.0
    
    @classmethod
    def from_loop_candidate(
        cls,
        candidate: LoopCandidate,
        track: TrackRecord,
        name: Optional[str] = None
    ) -> RemixCell:
        """Create RemixCell from LoopCandidate.
        
        Args:
            candidate: Loop candidate to convert
            track: Source track record
            name: Optional custom name (defaults to auto-generated)
            
        Returns:
            RemixCell configured from loop candidate
        """
        if name is None:
            name = f"{track.title} {candidate.start_time:.1f}s"
        
        return cls(
            name=name,
            audio_path=track.path,
            start_time=candidate.start_time,
            end_time=candidate.end_time,
            bpm=track.global_bpm or 0,
            key=track.key or "",
            color=cls._energy_to_color(candidate.energy),
            one_shot=False,
            sync=True
        )
    
    @staticmethod
    def _energy_to_color(energy: float) -> int:
        """Map energy level to Traktor color (0-7).
        
        Colors:
        0: Blue (low energy)
        1: Purple
        2: Pink
        3: Red
        4: Orange
        5: Yellow
        6: Green
        7: White (high energy)
        """
        if energy < 0.2:
            return 0  # Blue
        elif energy < 0.35:
            return 1  # Purple
        elif energy < 0.5:
            return 2  # Pink
        elif energy < 0.65:
            return 3  # Red
        elif energy < 0.75:
            return 4  # Orange
        elif energy < 0.85:
            return 5  # Yellow
        else:
            return 6  # Green


@dataclass
class RemixSlot:
    """One slot in Remix Deck (4 cells).
    
    Attributes:
        slot_number: Slot index (0-15)
        cells: List of RemixCell objects (max 4)
        volume: Slot volume (0.0-1.0)
        filter: Filter amount (-1.0 to 1.0)
        muted: If True, slot is muted
    """
    slot_number: int
    cells: list[RemixCell] = field(default_factory=list)
    volume: float = 0.75
    filter: float = 0.0
    muted: bool = False
    
    def add_cell(self, cell: RemixCell) -> bool:
        """Add cell to slot.
        
        Args:
            cell: RemixCell to add
            
        Returns:
            True if added, False if slot is full
        """
        if len(self.cells) >= 4:
            return False
        
        self.cells.append(cell)
        return True
    
    @property
    def is_full(self) -> bool:
        """Check if slot has 4 cells."""
        return len(self.cells) >= 4
    
    @property
    def is_empty(self) -> bool:
        """Check if slot has no cells."""
        return len(self.cells) == 0


class RemixDeckBuilder:
    """Build Traktor Remix Decks from loop candidates and samples.
    
    A Remix Deck contains 16 slots, each with up to 4 cells (64 cells total).
    """
    
    def __init__(self, name: str = "Remix Deck"):
        """Initialize Remix Deck builder.
        
        Args:
            name: Remix deck name
        """
        self.name = name
        self.slots: list[RemixSlot] = [RemixSlot(slot_number=i) for i in range(16)]
    
    def add_cell(self, cell: RemixCell, slot_number: Optional[int] = None) -> bool:
        """Add cell to deck.
        
        Args:
            cell: RemixCell to add
            slot_number: Optional slot number (0-15), auto-assigns if None
            
        Returns:
            True if added, False if deck is full
        """
        if slot_number is not None:
            if 0 <= slot_number < 16:
                return self.slots[slot_number].add_cell(cell)
            return False
        
        # Auto-assign to first available slot
        for slot in self.slots:
            if not slot.is_full:
                return slot.add_cell(cell)
        
        return False
    
    def add_loop_candidate(
        self,
        candidate: LoopCandidate,
        track: TrackRecord,
        slot_number: Optional[int] = None
    ) -> bool:
        """Add loop candidate as remix cell.
        
        Args:
            candidate: Loop candidate to add
            track: Source track record
            slot_number: Optional slot number
            
        Returns:
            True if added successfully
        """
        cell = RemixCell.from_loop_candidate(candidate, track)
        return self.add_cell(cell, slot_number)
    
    def arrange_by_energy(self):
        """Rearrange cells by energy level (low to high across slots)."""
        all_cells = []
        for slot in self.slots:
            all_cells.extend(slot.cells)
            slot.cells.clear()
        
        # Sort by energy (color is energy-mapped)
        all_cells.sort(key=lambda c: c.color)
        
        # Redistribute
        for cell in all_cells:
            self.add_cell(cell)
    
    def arrange_by_key(self):
        """Rearrange cells by musical key (group harmonically compatible)."""
        all_cells = []
        for slot in self.slots:
            all_cells.extend(slot.cells)
            slot.cells.clear()
        
        # Sort by key
        all_cells.sort(key=lambda c: c.key)
        
        # Redistribute
        for cell in all_cells:
            self.add_cell(cell)
    
    def arrange_by_bpm(self):
        """Rearrange cells by BPM (low to high)."""
        all_cells = []
        for slot in self.slots:
            all_cells.extend(slot.cells)
            slot.cells.clear()
        
        # Sort by BPM
        all_cells.sort(key=lambda c: c.bpm)
        
        # Redistribute
        for cell in all_cells:
            self.add_cell(cell)
    
    def get_cell_count(self) -> int:
        """Get total number of cells in deck."""
        return sum(len(slot.cells) for slot in self.slots)
    
    def get_slot_usage(self) -> dict[str, int]:
        """Get slot usage statistics.
        
        Returns:
            Dict with 'used', 'full', 'empty', 'total_cells'
        """
        used = sum(1 for slot in self.slots if not slot.is_empty)
        full = sum(1 for slot in self.slots if slot.is_full)
        empty = sum(1 for slot in self.slots if slot.is_empty)
        total_cells = self.get_cell_count()
        
        return {
            'used': used,
            'full': full,
            'empty': empty,
            'total_cells': total_cells,
            'capacity': 64,
            'utilization': total_cells / 64.0
        }


class SamplePackBuilder:
    """Build sample packs with multiple Remix Decks.
    
    A sample pack can contain multiple Remix Decks, each organized
    by theme, key, genre, or other criteria.
    """
    
    def __init__(self, name: str, description: str = ""):
        """Initialize sample pack builder.
        
        Args:
            name: Sample pack name
            description: Pack description
        """
        self.name = name
        self.description = description
        self.decks: list[RemixDeckBuilder] = []
        self.metadata: dict = {}
    
    def add_deck(self, deck: RemixDeckBuilder) -> int:
        """Add Remix Deck to pack.
        
        Args:
            deck: RemixDeckBuilder to add
            
        Returns:
            Deck index in pack
        """
        self.decks.append(deck)
        return len(self.decks) - 1
    
    def create_deck(self, name: str) -> RemixDeckBuilder:
        """Create and add new Remix Deck.
        
        Args:
            name: Deck name
            
        Returns:
            New RemixDeckBuilder
        """
        deck = RemixDeckBuilder(name=name)
        self.add_deck(deck)
        return deck
    
    def organize_by_key(self, track_records: list[TrackRecord]):
        """Organize loop candidates by musical key into separate decks.
        
        Args:
            track_records: List of TrackRecords with loop candidates
        """
        # Group by key
        by_key: dict[str, list[tuple[LoopCandidate, TrackRecord]]] = defaultdict(list)
        
        for track in track_records:
            key = track.key or "Unknown"
            for candidate in track.loop_candidates:
                by_key[key].append((candidate, track))
        
        # Create deck for each key
        for key, candidates in sorted(by_key.items()):
            deck = self.create_deck(f"Key: {key}")
            
            for candidate, track in candidates:
                deck.add_loop_candidate(candidate, track)
    
    def organize_by_energy(
        self,
        track_records: list[TrackRecord],
        bins: Literal[2, 3, 4] = 3
    ):
        """Organize loop candidates by energy level into separate decks.
        
        Args:
            track_records: List of TrackRecords with loop candidates
            bins: Number of energy bins (2=Low/High, 3=Low/Mid/High, 4=Low/Mid/High/Peak)
        """
        # Collect all candidates with energy
        candidates_with_energy = []
        for track in track_records:
            for candidate in track.loop_candidates:
                candidates_with_energy.append((candidate, track, candidate.energy))
        
        # Create energy bins
        if bins == 2:
            labels = ["Low Energy", "High Energy"]
            thresholds = [0.5]
        elif bins == 3:
            labels = ["Low Energy", "Mid Energy", "High Energy"]
            thresholds = [0.33, 0.67]
        else:  # bins == 4
            labels = ["Low Energy", "Mid Energy", "High Energy", "Peak Energy"]
            thresholds = [0.25, 0.5, 0.75]
        
        # Create decks
        decks = [self.create_deck(label) for label in labels]
        
        # Assign candidates to bins
        for candidate, track, energy in candidates_with_energy:
            bin_index = 0
            for i, threshold in enumerate(thresholds):
                if energy >= threshold:
                    bin_index = i + 1
            
            decks[bin_index].add_loop_candidate(candidate, track)
    
    def organize_by_bars(self, track_records: list[TrackRecord]):
        """Organize loop candidates by length (bars) into separate decks.
        
        Args:
            track_records: List of TrackRecords with loop candidates
        """
        # Define bar length categories
        categories = [
            (0, 2, "Short Loops (0-2 bars)"),
            (2, 4, "Medium Loops (2-4 bars)"),
            (4, 8, "Long Loops (4-8 bars)"),
            (8, float('inf'), "Extra Long Loops (8+ bars)")
        ]
        
        decks = [self.create_deck(label) for _, _, label in categories]
        
        for track in track_records:
            for candidate in track.loop_candidates:
                # Create temporary cell to calculate bars
                cell = RemixCell.from_loop_candidate(candidate, track)
                bars = cell.bars
                
                # Find appropriate deck
                for i, (min_bars, max_bars, _) in enumerate(categories):
                    if min_bars <= bars < max_bars:
                        decks[i].add_loop_candidate(candidate, track)
                        break
    
    def get_pack_statistics(self) -> dict:
        """Get sample pack statistics.
        
        Returns:
            Dict with pack stats (decks, cells, utilization, etc.)
        """
        total_cells = sum(deck.get_cell_count() for deck in self.decks)
        total_capacity = len(self.decks) * 64
        
        stats = {
            'name': self.name,
            'decks': len(self.decks),
            'total_cells': total_cells,
            'total_capacity': total_capacity,
            'utilization': total_cells / total_capacity if total_capacity > 0 else 0,
            'deck_stats': []
        }
        
        for deck in self.decks:
            deck_stats = deck.get_slot_usage()
            deck_stats['name'] = deck.name
            stats['deck_stats'].append(deck_stats)
        
        return stats


def build_remix_deck_from_track(
    track: TrackRecord,
    arrange_by: Literal['energy', 'key', 'bpm', 'time'] = 'energy'
) -> RemixDeckBuilder:
    """Build Remix Deck from a single track's loop candidates.
    
    Args:
        track: TrackRecord with loop candidates
        arrange_by: How to arrange cells ('energy', 'key', 'bpm', 'time')
        
    Returns:
        Configured RemixDeckBuilder
    """
    deck = RemixDeckBuilder(name=f"{track.title} Loops")
    
    for candidate in track.loop_candidates:
        deck.add_loop_candidate(candidate, track)
    
    # Arrange cells
    if arrange_by == 'energy':
        deck.arrange_by_energy()
    elif arrange_by == 'key':
        deck.arrange_by_key()
    elif arrange_by == 'bpm':
        deck.arrange_by_bpm()
    # 'time' keeps original order
    
    return deck


def build_sample_pack_from_catalog(
    tracks: list[TrackRecord],
    pack_name: str,
    organization: Literal['key', 'energy', 'bars'] = 'key'
) -> SamplePackBuilder:
    """Build sample pack from catalog tracks.
    
    Args:
        tracks: List of TrackRecords with loop candidates
        pack_name: Sample pack name
        organization: Organization strategy ('key', 'energy', 'bars')
        
    Returns:
        Configured SamplePackBuilder
    """
    pack = SamplePackBuilder(
        name=pack_name,
        description=f"Auto-generated pack from {len(tracks)} tracks"
    )
    
    if organization == 'key':
        pack.organize_by_key(tracks)
    elif organization == 'energy':
        pack.organize_by_energy(tracks, bins=3)
    elif organization == 'bars':
        pack.organize_by_bars(tracks)
    
    return pack
