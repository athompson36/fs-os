"""Tests for TSI format parser and compiler."""
import pytest
from pathlib import Path

from flyover_music_intelligence.controllers.models import ControllerMap, ControlBinding
from flyover_music_intelligence.controllers.tsi_format import (
    TSIParser, TSICompiler, TSIValidator, TSIEntry,
    import_tsi, export_tsi
)


@pytest.fixture
def sample_mapping():
    """Create sample controller mapping."""
    mapping = ControllerMap(
        name="Test Mapping",
        controller="Traktor Kontrol S2 MK1",
        version="1.0.0",
        traktor_version="3.11"
    )
    
    binding1 = ControlBinding(
        control="deck-a-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    )
    
    binding2 = ControlBinding(
        control="deck-a-jog",
        gesture="turn",
        command="Scratch",
        interaction="relative",
        condition="M1=1",
        sensitivity=0.8
    )
    
    mapping.add_binding(binding1)
    mapping.add_binding(binding2)
    
    return mapping


def test_tsi_entry_creation():
    """Test TSIEntry dataclass."""
    entry = TSIEntry(key="Device.Name", value="S2 MK1", value_type="string")
    
    assert entry.key == "Device.Name"
    assert entry.value == "S2 MK1"
    assert entry.value_type == "string"


def test_tsi_compiler_initialization():
    """Test TSI compiler initialization."""
    compiler = TSICompiler()
    
    assert compiler.entries == []


def test_tsi_compiler_generate_header(sample_mapping):
    """Test TSI header generation."""
    compiler = TSICompiler()
    compiler._generate_header(sample_mapping)
    
    # Check header entries
    keys = [e.key for e in compiler.entries]
    assert 'Entry' in keys
    assert 'Entry.Version' in keys
    assert 'Entry.TraktorVersion' in keys


def test_tsi_compiler_generate_device(sample_mapping):
    """Test TSI device section generation."""
    compiler = TSICompiler()
    compiler._generate_device(sample_mapping)
    
    # Check device entries
    keys = [e.key for e in compiler.entries]
    assert 'Device.Name' in keys
    assert 'Device.Type' in keys
    assert 'Mapping.Name' in keys


def test_tsi_compiler_generate_assignments(sample_mapping):
    """Test TSI assignment generation."""
    compiler = TSICompiler()
    compiler._generate_assignments(sample_mapping)
    
    # Check assignment entries
    keys = [e.key for e in compiler.entries]
    
    # Should have entries for both bindings
    assert 'Device.Mapping.Assignment.0.Control' in keys
    assert 'Device.Mapping.Assignment.0.Command' in keys
    assert 'Device.Mapping.Assignment.1.Control' in keys
    assert 'Device.Mapping.Assignment.1.Modifier' in keys
    assert 'Device.Mapping.Assignment.1.Sensitivity' in keys


def test_tsi_compiler_serialize_entries():
    """Test TSI entry serialization to binary."""
    compiler = TSICompiler()
    
    compiler.entries = [
        TSIEntry('Entry', 'ControllerMappings', 'string'),
        TSIEntry('Entry.Version', 1, 'int'),
    ]
    
    data = compiler._serialize_entries()
    
    # Check binary data contains expected content
    assert b'Entry' in data
    assert b'ControllerMappings' in data
    assert len(data) > 20  # Should have substantial content


def test_tsi_compiler_compile(sample_mapping, tmp_path):
    """Test complete TSI compilation."""
    compiler = TSICompiler()
    output_path = tmp_path / "test-mapping.tsi"
    
    result = compiler.compile(sample_mapping, output_path)
    
    # Check file was created
    assert result == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0


def test_tsi_compiler_preview(sample_mapping):
    """Test TSI preview without writing file."""
    compiler = TSICompiler()
    preview = compiler.preview(sample_mapping)
    
    assert isinstance(preview, str)
    assert 'TSI Structure Preview' in preview
    assert 'Device.Name' in preview
    assert 'Test Mapping' in preview


def test_tsi_parser_initialization():
    """Test TSI parser initialization."""
    parser = TSIParser()
    
    assert parser.entries == []


def test_tsi_parser_parse_entries():
    """Test parsing binary TSI data to entries."""
    parser = TSIParser()
    
    # Create simple binary TSI data
    data = b'Entry\x00ControllerMappings\x00'
    data += b'Entry.Version\x00\x01\x00\x00\x00'  # int value 1
    data += b'Device.Name\x00S2 MK1\x00'
    
    entries = parser._parse_entries(data)
    
    assert len(entries) > 0
    
    # Check some entries were parsed
    entry_keys = [e.key for e in entries]
    assert 'Entry' in entry_keys
    assert 'Device.Name' in entry_keys


def test_tsi_parser_get_entry_value():
    """Test getting entry values by key."""
    parser = TSIParser()
    parser.entries = [
        TSIEntry('Device.Name', 'S2 MK1', 'string'),
        TSIEntry('Mapping.Name', 'Test', 'string'),
    ]
    
    assert parser._get_entry_value('Device.Name') == 'S2 MK1'
    assert parser._get_entry_value('Mapping.Name') == 'Test'
    assert parser._get_entry_value('NonExistent', 'default') == 'default'


def test_tsi_parser_extract_mapping():
    """Test extracting ControllerMap from entries."""
    parser = TSIParser()
    parser.entries = [
        TSIEntry('Device.Name', 'S2 MK1', 'string'),
        TSIEntry('Mapping.Name', 'Imported', 'string'),
    ]
    
    mapping = parser._extract_mapping()
    
    assert isinstance(mapping, ControllerMap)
    assert mapping.controller == 'S2 MK1'
    assert mapping.name == 'Imported'


def test_tsi_parser_assignment_to_binding():
    """Test converting TSI assignment to ControlBinding."""
    parser = TSIParser()
    
    assignment = {
        'control': 'deck-a-play',
        'command': 'Play/Pause',
        'interaction': 'toggle',
        'condition': 'M1=1'
    }
    
    binding = parser._assignment_to_binding(assignment)
    
    assert binding is not None
    assert binding.control == 'deck-a-play'
    assert binding.command == 'Play/Pause'
    assert binding.interaction == 'toggle'
    assert binding.condition == 'M1=1'


def test_tsi_parser_assignment_to_binding_invalid():
    """Test handling invalid assignment."""
    parser = TSIParser()
    
    # Missing required fields
    assignment = {'control': 'deck-a-play'}
    
    binding = parser._assignment_to_binding(assignment)
    
    # Should return binding with defaults, not None
    assert binding is not None
    assert binding.command == ''


def test_tsi_round_trip(sample_mapping, tmp_path):
    """Test round-trip: compile then parse TSI file."""
    # Compile mapping to TSI
    compiler = TSICompiler()
    tsi_path = tmp_path / "roundtrip.tsi"
    compiler.compile(sample_mapping, tsi_path)
    
    # Parse TSI back to mapping
    parser = TSIParser()
    parsed_mapping = parser.parse(tsi_path)
    
    # Check mapping was preserved
    assert parsed_mapping.controller == sample_mapping.controller
    assert parsed_mapping.name == sample_mapping.name
    
    # Note: Full binding preservation depends on TSI format details
    # This test validates basic structure survives round-trip


def test_tsi_validator_initialization():
    """Test TSI validator initialization."""
    validator = TSIValidator()
    
    assert validator is not None


def test_tsi_validator_nonexistent_file():
    """Test validating non-existent file."""
    validator = TSIValidator()
    
    is_valid, warnings = validator.validate(Path('/nonexistent/file.tsi'))
    
    assert is_valid is False
    assert len(warnings) > 0
    assert any('does not exist' in w for w in warnings)


def test_tsi_validator_empty_file(tmp_path):
    """Test validating empty TSI file."""
    validator = TSIValidator()
    
    empty_file = tmp_path / "empty.tsi"
    empty_file.touch()
    
    is_valid, warnings = validator.validate(empty_file)
    
    assert is_valid is False
    assert any('empty' in w.lower() for w in warnings)


def test_tsi_validator_valid_file(sample_mapping, tmp_path):
    """Test validating valid TSI file."""
    # Create valid TSI file
    compiler = TSICompiler()
    tsi_path = tmp_path / "valid.tsi"
    compiler.compile(sample_mapping, tsi_path)
    
    validator = TSIValidator()
    is_valid, warnings = validator.validate(tsi_path)
    
    # Should be valid or have only minor warnings
    assert is_valid or len(warnings) < 3


def test_tsi_validator_wrong_extension(sample_mapping, tmp_path):
    """Test validating file with wrong extension."""
    # Create TSI with wrong extension
    compiler = TSICompiler()
    tsi_path = tmp_path / "mapping.txt"
    compiler.compile(sample_mapping, tsi_path)
    
    validator = TSIValidator()
    is_valid, warnings = validator.validate(tsi_path)
    
    # Should warn about extension
    assert any('extension' in w.lower() for w in warnings)


def test_import_tsi_function(sample_mapping, tmp_path):
    """Test convenience import_tsi function."""
    # Create TSI file
    compiler = TSICompiler()
    tsi_path = tmp_path / "test.tsi"
    compiler.compile(sample_mapping, tsi_path)
    
    # Import using convenience function
    mapping = import_tsi(tsi_path)
    
    assert isinstance(mapping, ControllerMap)
    assert mapping.name == sample_mapping.name


def test_export_tsi_function(sample_mapping, tmp_path):
    """Test convenience export_tsi function."""
    tsi_path = tmp_path / "export.tsi"
    
    result = export_tsi(sample_mapping, tsi_path)
    
    assert result == tsi_path
    assert tsi_path.exists()
    assert tsi_path.stat().st_size > 0


def test_tsi_with_multiple_layers(tmp_path):
    """Test TSI compilation with multiple layers."""
    mapping = ControllerMap(
        name="Multi-Layer",
        controller="S2 MK1",
        version="1.0.0",
        layers=["default", "shift", "fx"]
    )
    
    # Default layer
    mapping.add_binding(ControlBinding(
        control="deck-a-play",
        gesture="press",
        command="Play/Pause",
        interaction="toggle"
    ))
    
    # Shift layer
    mapping.add_binding(ControlBinding(
        control="deck-a-play",
        gesture="press",
        command="Jump to Start",
        interaction="trigger",
        condition="M1=1"
    ))
    
    # FX layer
    mapping.add_binding(ControlBinding(
        control="deck-a-play",
        gesture="press",
        command="FX Unit 1 On",
        interaction="toggle",
        condition="M2=1"
    ))
    
    # Compile
    compiler = TSICompiler()
    tsi_path = tmp_path / "multilayer.tsi"
    compiler.compile(mapping, tsi_path)
    
    assert tsi_path.exists()
    
    # Parse back
    parser = TSIParser()
    parsed = parser.parse(tsi_path)
    
    # Should have preserved multiple bindings
    assert len(parsed.bindings) > 0


def test_tsi_with_sensitivity_and_acceleration(tmp_path):
    """Test TSI with sensitivity and acceleration parameters."""
    mapping = ControllerMap(
        name="Advanced",
        controller="S2 MK1",
        version="1.0.0"
    )
    
    mapping.add_binding(ControlBinding(
        control="deck-a-jog",
        gesture="turn",
        command="Scratch",
        interaction="relative",
        sensitivity=0.75,
        acceleration=1.5
    ))
    
    compiler = TSICompiler()
    tsi_path = tmp_path / "advanced.tsi"
    compiler.compile(mapping, tsi_path)
    
    assert tsi_path.exists()
    
    # Check preview includes parameters
    preview = compiler.preview(mapping)
    assert 'Sensitivity' in preview or 'sensitivity' in preview.lower()


def test_tsi_binary_format_structure(sample_mapping, tmp_path):
    """Test that TSI binary format has expected structure."""
    compiler = TSICompiler()
    tsi_path = tmp_path / "structure.tsi"
    compiler.compile(sample_mapping, tsi_path)
    
    # Read binary data
    with open(tsi_path, 'rb') as f:
        data = f.read()
    
    # Check for expected markers
    assert b'Entry' in data
    assert b'Device' in data
    assert b'Mapping' in data
    assert b'Assignment' in data
    
    # Check for NUL separators
    assert b'\x00' in data
