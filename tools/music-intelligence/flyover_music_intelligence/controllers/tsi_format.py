"""Traktor TSI (Controller Mapping) file format parser and generator.

Traktor .tsi files are binary files with a structured format:
- NUL-separated key-value pairs
- Hierarchical structure with Entry/Devices/Device sections
- MIDI assignments, control mappings, and modifier conditions
- Binary-encoded integers, floats, and strings

This module provides:
- TSI file parsing (import existing mappings)
- TSI file generation (compile JSON mappings to binary)
- Validation and error handling
- Support for MIDI controllers (Native Instruments and generic)
"""
from __future__ import annotations

import struct
from pathlib import Path
from typing import Optional, Any
from dataclasses import dataclass

from .models import ControllerMap, ControlBinding


@dataclass
class TSIEntry:
    """Single key-value entry in TSI file."""
    key: str
    value: Any
    value_type: str  # 'string', 'int', 'float'


class TSIParser:
    """Parse Traktor .tsi files to extract controller mappings.
    
    TSI Format Structure:
    - File starts with header (Entry, version info)
    - Devices section contains controller definitions
    - Each Device has Mapping entries with assignments
    - Assignments contain control, command, interaction, and condition data
    """
    
    def __init__(self):
        """Initialize TSI parser."""
        self.entries: list[TSIEntry] = []
    
    def parse(self, tsi_path: Path) -> ControllerMap:
        """Parse TSI file to ControllerMap.
        
        Args:
            tsi_path: Path to .tsi file
            
        Returns:
            ControllerMap extracted from TSI
            
        Raises:
            ValueError: If TSI file is invalid or corrupted
        """
        if not tsi_path.exists():
            raise FileNotFoundError(f"TSI file not found: {tsi_path}")
        
        with open(tsi_path, 'rb') as f:
            data = f.read()
        
        # Parse binary data into entries
        self.entries = self._parse_entries(data)
        
        # Extract mapping information
        mapping = self._extract_mapping()
        
        return mapping
    
    def _parse_entries(self, data: bytes) -> list[TSIEntry]:
        """Parse raw TSI binary data into key-value entries.
        
        Args:
            data: Raw TSI file bytes
            
        Returns:
            List of TSIEntry objects
        """
        entries = []
        offset = 0
        
        while offset < len(data):
            # Read key (NUL-terminated string)
            key_end = data.find(b'\x00', offset)
            if key_end == -1:
                break
            
            key = data[offset:key_end].decode('utf-8', errors='ignore')
            offset = key_end + 1
            
            # Determine value type and read value
            if offset >= len(data):
                break
            
            # Check for common patterns
            if key.endswith('.value') or key.endswith('.data'):
                # String value (NUL-terminated)
                value_end = data.find(b'\x00', offset)
                if value_end == -1:
                    value_end = len(data)
                
                value = data[offset:value_end].decode('utf-8', errors='ignore')
                offset = value_end + 1
                entries.append(TSIEntry(key, value, 'string'))
            
            elif key.endswith('.type') or key.endswith('.id'):
                # Integer value (4 bytes)
                if offset + 4 <= len(data):
                    value = struct.unpack('<I', data[offset:offset+4])[0]
                    offset += 4
                    entries.append(TSIEntry(key, value, 'int'))
            
            else:
                # Try string by default
                value_end = data.find(b'\x00', offset)
                if value_end == -1:
                    value_end = min(offset + 256, len(data))
                
                value = data[offset:value_end].decode('utf-8', errors='ignore')
                offset = value_end + 1
                entries.append(TSIEntry(key, value, 'string'))
        
        return entries
    
    def _extract_mapping(self) -> ControllerMap:
        """Extract ControllerMap from parsed entries.
        
        Returns:
            ControllerMap with bindings
        """
        # Extract device information
        device_name = self._get_entry_value('Device.Name', 'Unknown Controller')
        mapping_name = self._get_entry_value('Mapping.Name', 'Imported Mapping')
        
        mapping = ControllerMap(
            name=mapping_name,
            controller=device_name,
            version='1.0.0',
            notes='Imported from TSI file'
        )
        
        # Extract assignments
        assignments = self._extract_assignments()
        
        for assignment in assignments:
            binding = self._assignment_to_binding(assignment)
            if binding:
                mapping.add_binding(binding)
        
        return mapping
    
    def _get_entry_value(self, key_pattern: str, default: Any = None) -> Any:
        """Get value for entry matching key pattern.
        
        Args:
            key_pattern: Key to search for
            default: Default value if not found
            
        Returns:
            Entry value or default
        """
        for entry in self.entries:
            if key_pattern in entry.key:
                return entry.value
        return default
    
    def _extract_assignments(self) -> list[dict]:
        """Extract assignment dictionaries from entries.
        
        Returns:
            List of assignment dictionaries
        """
        assignments = []
        current_assignment = {}
        
        for entry in self.entries:
            if 'Assignment' in entry.key:
                # Extract assignment fields
                if 'Control' in entry.key:
                    current_assignment['control'] = entry.value
                elif 'Command' in entry.key:
                    current_assignment['command'] = entry.value
                elif 'Interaction' in entry.key:
                    current_assignment['interaction'] = entry.value
                elif 'Modifier' in entry.key:
                    current_assignment['condition'] = entry.value
                
                # Check if assignment is complete
                if 'control' in current_assignment and 'command' in current_assignment:
                    assignments.append(current_assignment.copy())
                    current_assignment = {}
        
        return assignments
    
    def _assignment_to_binding(self, assignment: dict) -> Optional[ControlBinding]:
        """Convert TSI assignment dict to ControlBinding.
        
        Args:
            assignment: Assignment dictionary
            
        Returns:
            ControlBinding or None if invalid
        """
        try:
            return ControlBinding(
                control=assignment.get('control', 'unknown'),
                gesture='press',  # Default gesture
                command=assignment.get('command', ''),
                interaction=assignment.get('interaction', 'toggle'),
                condition=assignment.get('condition')
            )
        except Exception:
            return None


class TSICompiler:
    """Compile JSON controller mappings to Traktor .tsi binary format.
    
    Generates valid .tsi files that can be imported into Traktor.
    """
    
    def __init__(self):
        """Initialize TSI compiler."""
        self.entries: list[TSIEntry] = []
    
    def compile(self, mapping: ControllerMap, output_path: Path) -> Path:
        """Compile ControllerMap to TSI file.
        
        Args:
            mapping: Controller mapping to compile
            output_path: Path for output .tsi file
            
        Returns:
            Path to generated TSI file
            
        Raises:
            ValueError: If mapping is invalid
        """
        # Generate TSI entries from mapping
        self._generate_header(mapping)
        self._generate_device(mapping)
        self._generate_assignments(mapping)
        
        # Write binary TSI file
        data = self._serialize_entries()
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'wb') as f:
            f.write(data)
        
        return output_path
    
    def _generate_header(self, mapping: ControllerMap):
        """Generate TSI file header entries.
        
        Args:
            mapping: Controller mapping
        """
        self.entries.append(TSIEntry('Entry', 'ControllerMappings', 'string'))
        self.entries.append(TSIEntry('Entry.Version', 1, 'int'))
        self.entries.append(TSIEntry('Entry.TraktorVersion', mapping.traktor_version, 'string'))
    
    def _generate_device(self, mapping: ControllerMap):
        """Generate device section entries.
        
        Args:
            mapping: Controller mapping
        """
        self.entries.append(TSIEntry('Device.Name', mapping.controller, 'string'))
        self.entries.append(TSIEntry('Device.Type', 'Generic MIDI', 'string'))
        self.entries.append(TSIEntry('Mapping.Name', mapping.name, 'string'))
        self.entries.append(TSIEntry('Mapping.Version', mapping.version, 'string'))
    
    def _generate_assignments(self, mapping: ControllerMap):
        """Generate assignment entries from bindings.
        
        Args:
            mapping: Controller mapping
        """
        for idx, binding in enumerate(mapping.bindings):
            prefix = f'Device.Mapping.Assignment.{idx}'
            
            self.entries.append(TSIEntry(f'{prefix}.Control', binding.control, 'string'))
            self.entries.append(TSIEntry(f'{prefix}.Command', binding.command, 'string'))
            self.entries.append(TSIEntry(f'{prefix}.Interaction', binding.interaction, 'string'))
            
            if binding.condition:
                self.entries.append(TSIEntry(f'{prefix}.Modifier', binding.condition, 'string'))
            
            if binding.value is not None:
                self.entries.append(TSIEntry(f'{prefix}.Value', str(binding.value), 'string'))
            
            if binding.sensitivity is not None:
                self.entries.append(TSIEntry(f'{prefix}.Sensitivity', str(binding.sensitivity), 'string'))
    
    def _serialize_entries(self) -> bytes:
        """Serialize entries to binary TSI format.
        
        Returns:
            Binary TSI data
        """
        data = bytearray()
        
        for entry in self.entries:
            # Write key
            data.extend(entry.key.encode('utf-8'))
            data.append(0)  # NUL terminator
            
            # Write value based on type
            if entry.value_type == 'string':
                data.extend(str(entry.value).encode('utf-8'))
                data.append(0)  # NUL terminator
            
            elif entry.value_type == 'int':
                data.extend(struct.pack('<I', entry.value))
            
            elif entry.value_type == 'float':
                data.extend(struct.pack('<f', entry.value))
        
        return bytes(data)
    
    def preview(self, mapping: ControllerMap) -> str:
        """Preview TSI structure without writing file.
        
        Args:
            mapping: Controller mapping
            
        Returns:
            Human-readable TSI structure
        """
        self._generate_header(mapping)
        self._generate_device(mapping)
        self._generate_assignments(mapping)
        
        preview = []
        preview.append("TSI Structure Preview")
        preview.append("=" * 50)
        
        for entry in self.entries:
            preview.append(f"{entry.key}: {entry.value} ({entry.value_type})")
        
        return "\n".join(preview)


class TSIValidator:
    """Validate TSI files for compatibility and correctness."""
    
    def validate(self, tsi_path: Path) -> tuple[bool, list[str]]:
        """Validate TSI file.
        
        Args:
            tsi_path: Path to TSI file
            
        Returns:
            Tuple of (is_valid, list of warnings)
        """
        warnings = []
        
        if not tsi_path.exists():
            return False, ["File does not exist"]
        
        if tsi_path.suffix.lower() != '.tsi':
            warnings.append("File extension is not .tsi")
        
        if tsi_path.stat().st_size == 0:
            return False, ["File is empty"]
        
        if tsi_path.stat().st_size < 100:
            warnings.append("File is unusually small")
        
        # Try to parse
        try:
            parser = TSIParser()
            mapping = parser.parse(tsi_path)
            
            if len(mapping.bindings) == 0:
                warnings.append("No bindings found in TSI file")
        
        except Exception as e:
            return False, [f"Parse error: {str(e)}"]
        
        return len(warnings) == 0 or all('unusually small' in w for w in warnings), warnings


def import_tsi(tsi_path: Path) -> ControllerMap:
    """Import TSI file to ControllerMap.
    
    Args:
        tsi_path: Path to .tsi file
        
    Returns:
        Parsed ControllerMap
    """
    parser = TSIParser()
    return parser.parse(tsi_path)


def export_tsi(mapping: ControllerMap, output_path: Path) -> Path:
    """Export ControllerMap to TSI file.
    
    Args:
        mapping: Controller mapping
        output_path: Path for output .tsi file
        
    Returns:
        Path to generated TSI file
    """
    compiler = TSICompiler()
    return compiler.compile(mapping, output_path)
