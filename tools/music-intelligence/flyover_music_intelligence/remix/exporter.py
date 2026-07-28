"""Export Remix Decks to Traktor-compatible formats.

Traktor Remix Sets are stored as XML files with embedded metadata about
cells, slots, and sample references.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional
from datetime import datetime

from .builder import RemixDeckBuilder, RemixCell, RemixSlot, SamplePackBuilder


class RemixSetExporter:
    """Export Remix Decks to Traktor Remix Set XML format.
    
    Traktor Remix Sets (.trak files) are XML files that reference
    audio samples and define cell/slot configurations.
    """
    
    def __init__(self):
        """Initialize Remix Set exporter."""
        self.version = "1.0.0"
    
    def export_deck(
        self,
        deck: RemixDeckBuilder,
        output_path: Path,
        collection_path: Optional[Path] = None
    ) -> Path:
        """Export Remix Deck to Traktor Remix Set XML.
        
        Args:
            deck: RemixDeckBuilder to export
            output_path: Path for output .trak file
            collection_path: Optional path to Traktor collection.nml
            
        Returns:
            Path to exported file
        """
        # Create XML structure
        root = ET.Element('RemixSet')
        root.set('Version', '1')
        
        # Add metadata
        meta = ET.SubElement(root, 'Metadata')
        ET.SubElement(meta, 'Name').text = deck.name
        ET.SubElement(meta, 'CreatedAt').text = datetime.now().isoformat()
        ET.SubElement(meta, 'Generator').text = f'Flyover Music Intelligence {self.version}'
        
        # Add deck info
        deck_elem = ET.SubElement(root, 'Deck')
        deck_elem.set('Slots', '16')
        
        # Add slots
        for slot in deck.slots:
            if slot.is_empty:
                continue
            
            slot_elem = ET.SubElement(deck_elem, 'Slot')
            slot_elem.set('Number', str(slot.slot_number))
            slot_elem.set('Volume', f'{slot.volume:.2f}')
            slot_elem.set('Filter', f'{slot.filter:.2f}')
            slot_elem.set('Muted', str(slot.muted).lower())
            
            # Add cells
            for i, cell in enumerate(slot.cells):
                self._add_cell_element(slot_elem, cell, i)
        
        # Write XML file
        tree = ET.ElementTree(root)
        ET.indent(tree, space='  ')
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        tree.write(output_path, encoding='utf-8', xml_declaration=True)
        
        return output_path
    
    def _add_cell_element(self, parent: ET.Element, cell: RemixCell, cell_index: int):
        """Add cell element to XML.
        
        Args:
            parent: Parent XML element
            cell: RemixCell to add
            cell_index: Cell index in slot (0-3)
        """
        cell_elem = ET.SubElement(parent, 'Cell')
        cell_elem.set('Index', str(cell_index))
        cell_elem.set('Name', cell.name)
        cell_elem.set('Color', str(cell.color))
        cell_elem.set('OneShot', str(cell.one_shot).lower())
        cell_elem.set('Gate', str(cell.gate).lower())
        cell_elem.set('Sync', str(cell.sync).lower())
        
        # Audio reference
        audio_elem = ET.SubElement(cell_elem, 'Audio')
        audio_elem.set('Path', str(cell.audio_path))
        audio_elem.set('StartTime', f'{cell.start_time:.6f}')
        audio_elem.set('EndTime', f'{cell.end_time:.6f}')
        audio_elem.set('BPM', f'{cell.bpm:.2f}')
        audio_elem.set('Key', cell.key)
    
    def export_pack(
        self,
        pack: SamplePackBuilder,
        output_dir: Path,
        collection_path: Optional[Path] = None
    ) -> list[Path]:
        """Export sample pack (multiple Remix Decks).
        
        Args:
            pack: SamplePackBuilder to export
            output_dir: Directory for output files
            collection_path: Optional path to Traktor collection.nml
            
        Returns:
            List of exported file paths
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        exported_paths = []
        
        # Create pack metadata file
        pack_meta_path = output_dir / f"{pack.name}.json"
        self._write_pack_metadata(pack, pack_meta_path)
        exported_paths.append(pack_meta_path)
        
        # Export each deck
        for i, deck in enumerate(pack.decks):
            deck_filename = f"{pack.name}_{i+1:02d}_{deck.name}.trak"
            deck_filename = deck_filename.replace(' ', '_').replace('/', '_')
            
            deck_path = output_dir / deck_filename
            self.export_deck(deck, deck_path, collection_path)
            exported_paths.append(deck_path)
        
        return exported_paths
    
    def _write_pack_metadata(self, pack: SamplePackBuilder, output_path: Path):
        """Write sample pack metadata to JSON.
        
        Args:
            pack: SamplePackBuilder
            output_path: Path for metadata file
        """
        import json
        
        stats = pack.get_pack_statistics()
        
        metadata = {
            'name': pack.name,
            'description': pack.description,
            'created_at': datetime.now().isoformat(),
            'generator': f'Flyover Music Intelligence {self.version}',
            'statistics': stats,
            'metadata': pack.metadata
        }
        
        with open(output_path, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def preview_deck(self, deck: RemixDeckBuilder) -> str:
        """Generate text preview of Remix Deck structure.
        
        Args:
            deck: RemixDeckBuilder to preview
            
        Returns:
            Formatted text preview
        """
        lines = []
        lines.append(f"Remix Deck: {deck.name}")
        lines.append("=" * 60)
        
        stats = deck.get_slot_usage()
        lines.append(f"Cells: {stats['total_cells']}/{stats['capacity']} ({stats['utilization']:.1%} full)")
        lines.append(f"Slots: {stats['used']} used, {stats['full']} full, {stats['empty']} empty")
        lines.append("")
        
        for slot in deck.slots:
            if slot.is_empty:
                continue
            
            lines.append(f"Slot {slot.slot_number}: {len(slot.cells)} cell(s)")
            
            for i, cell in enumerate(slot.cells):
                lines.append(f"  Cell {i}: {cell.name}")
                lines.append(f"    Audio: {cell.audio_path.name}")
                lines.append(f"    Time: {cell.start_time:.2f}s - {cell.end_time:.2f}s ({cell.duration:.2f}s)")
                lines.append(f"    BPM: {cell.bpm:.1f}, Key: {cell.key}, Color: {cell.color}")
                lines.append(f"    Bars: ~{cell.bars:.1f}")
                
                modes = []
                if cell.one_shot:
                    modes.append("One-Shot")
                if cell.gate:
                    modes.append("Gate")
                if cell.sync:
                    modes.append("Sync")
                
                if modes:
                    lines.append(f"    Modes: {', '.join(modes)}")
                lines.append("")
        
        return "\n".join(lines)
    
    def preview_pack(self, pack: SamplePackBuilder) -> str:
        """Generate text preview of Sample Pack structure.
        
        Args:
            pack: SamplePackBuilder to preview
            
        Returns:
            Formatted text preview
        """
        lines = []
        lines.append(f"Sample Pack: {pack.name}")
        lines.append("=" * 60)
        lines.append(f"Description: {pack.description}")
        lines.append("")
        
        stats = pack.get_pack_statistics()
        lines.append(f"Decks: {stats['decks']}")
        lines.append(f"Total Cells: {stats['total_cells']}/{stats['total_capacity']} ({stats['utilization']:.1%})")
        lines.append("")
        
        for i, deck in enumerate(pack.decks):
            deck_stats = stats['deck_stats'][i]
            lines.append(f"Deck {i+1}: {deck.name}")
            lines.append(f"  Cells: {deck_stats['total_cells']}/{deck_stats['capacity']}")
            lines.append(f"  Slots: {deck_stats['used']} used, {deck_stats['full']} full")
            lines.append("")
        
        return "\n".join(lines)


def export_remix_deck(
    deck: RemixDeckBuilder,
    output_path: Path,
    preview: bool = True
) -> tuple[Path, Optional[str]]:
    """Convenience function to export Remix Deck.
    
    Args:
        deck: RemixDeckBuilder to export
        output_path: Path for output .trak file
        preview: If True, return preview text
        
    Returns:
        Tuple of (output path, preview text or None)
    """
    exporter = RemixSetExporter()
    
    path = exporter.export_deck(deck, output_path)
    preview_text = exporter.preview_deck(deck) if preview else None
    
    return path, preview_text


def export_sample_pack(
    pack: SamplePackBuilder,
    output_dir: Path,
    preview: bool = True
) -> tuple[list[Path], Optional[str]]:
    """Convenience function to export Sample Pack.
    
    Args:
        pack: SamplePackBuilder to export
        output_dir: Directory for output files
        preview: If True, return preview text
        
    Returns:
        Tuple of (list of output paths, preview text or None)
    """
    exporter = RemixSetExporter()
    
    paths = exporter.export_pack(pack, output_dir)
    preview_text = exporter.preview_pack(pack) if preview else None
    
    return paths, preview_text
