# TSI Format - Traktor Controller Mapping Files

Comprehensive documentation for parsing and generating Traktor `.tsi` (Controller Settings Import) files.

## Overview

Traktor `.tsi` files are binary files that contain controller mapping configurations. They can be imported into Traktor to load custom MIDI mappings for DJ controllers.

This module provides:
- **TSI Parser**: Import existing Traktor mappings from `.tsi` files
- **TSI Compiler**: Generate `.tsi` files from JSON mapping specifications
- **TSI Validator**: Validate `.tsi` files for correctness
- **Round-trip support**: Parse → Modify → Compile workflow

## TSI File Format

### Structure

TSI files use a binary format with the following characteristics:

1. **Key-Value Pairs**: NUL-separated (`\x00`) string pairs
2. **Hierarchical**: Nested sections (Entry, Devices, Mappings, Assignments)
3. **Type System**: Strings, integers (4-byte little-endian), and floats
4. **Binary Encoding**: UTF-8 strings with NUL terminators

### Format Sections

```
Entry
├── Entry.Version (int)
├── Entry.TraktorVersion (string)
└── Devices
    └── Device
        ├── Device.Name (string)
        ├── Device.Type (string)
        └── Mapping
            ├── Mapping.Name (string)
            ├── Mapping.Version (string)
            └── Assignments
                ├── Assignment.0
                │   ├── Control (string)
                │   ├── Command (string)
                │   ├── Interaction (string)
                │   ├── Modifier (string, optional)
                │   ├── Value (string, optional)
                │   └── Sensitivity (string, optional)
                └── Assignment.1
                    └── ...
```

### Binary Encoding

```
Key\0Value\0Key\0Value\0...
```

Where:
- `Key`: UTF-8 encoded string
- `\0`: NUL byte separator
- `Value`: String (NUL-terminated) or 4-byte integer (little-endian)

Example binary representation:

```
Entry\x00ControllerMappings\x00
Entry.Version\x00\x01\x00\x00\x00
Device.Name\x00Traktor Kontrol S2 MK1\x00
```

## Usage

### Importing TSI Files

```python
from flyover_music_intelligence.controllers import import_tsi

# Import existing Traktor mapping
mapping = import_tsi(Path("mappings/s2-custom.tsi"))

print(f"Mapping: {mapping.name}")
print(f"Controller: {mapping.controller}")
print(f"Bindings: {len(mapping.bindings)}")

# Access bindings
for binding in mapping.bindings:
    print(f"{binding.control} -> {binding.command}")
```

### Exporting TSI Files

```python
from flyover_music_intelligence.controllers import export_tsi, ControllerMap, ControlBinding

# Create mapping
mapping = ControllerMap(
    name="My Custom Mapping",
    controller="Traktor Kontrol S2 MK1",
    version="1.0.0"
)

# Add bindings
mapping.add_binding(ControlBinding(
    control="deck-a-sync",
    gesture="press",
    command="Sync",
    interaction="toggle"
))

# Export to TSI
export_tsi(mapping, Path("output/custom-mapping.tsi"))
```

### Using TSI Parser Directly

```python
from flyover_music_intelligence.controllers.tsi_format import TSIParser

parser = TSIParser()
mapping = parser.parse(Path("mapping.tsi"))

# Access parsed entries
for entry in parser.entries:
    print(f"{entry.key}: {entry.value} ({entry.value_type})")
```

### Using TSI Compiler Directly

```python
from flyover_music_intelligence.controllers.tsi_format import TSICompiler

compiler = TSICompiler()

# Preview TSI structure
preview = compiler.preview(mapping)
print(preview)

# Compile to file
output_path = compiler.compile(mapping, Path("output.tsi"))
```

### Validating TSI Files

```python
from flyover_music_intelligence.controllers.tsi_format import TSIValidator

validator = TSIValidator()
is_valid, warnings = validator.validate(Path("mapping.tsi"))

if is_valid:
    print("TSI file is valid")
else:
    print("Validation errors:")
    for warning in warnings:
        print(f"  - {warning}")
```

### Round-Trip Workflow

```python
from flyover_music_intelligence.controllers import import_tsi, export_tsi

# 1. Import existing mapping
original = import_tsi(Path("original.tsi"))

# 2. Modify mapping
original.name = "Modified Mapping"
original.add_binding(ControlBinding(
    control="deck-a-play",
    gesture="press",
    command="Jump to Start",
    interaction="trigger",
    condition="M1=1"
))

# 3. Export modified mapping
export_tsi(original, Path("modified.tsi"))
```

## Integration with Mapping Compiler

The `MappingCompiler` provides a high-level interface for TSI operations:

```python
from flyover_music_intelligence.controllers.compiler import MappingCompiler

compiler = MappingCompiler()

# Compile with validation
output_path, warnings = compiler.compile_to_tsi(
    mapping,
    Path("output.tsi"),
    validate=True
)

if warnings:
    print("Warnings:")
    for warning in warnings:
        print(f"  - {warning}")

# Import and validate
mapping = compiler.import_from_tsi(Path("input.tsi"))
is_valid, warnings = compiler.validate_tsi(Path("input.tsi"))

# Preview before compiling
preview = compiler.preview_tsi(mapping)
print(preview)
```

## TSI Entry Types

### String Entries

Device names, command names, control identifiers:

```python
TSIEntry(key="Device.Name", value="S2 MK1", value_type="string")
TSIEntry(key="Mapping.Assignment.0.Command", value="Sync", value_type="string")
```

### Integer Entries

Version numbers, device types, assignment counts:

```python
TSIEntry(key="Entry.Version", value=1, value_type="int")
TSIEntry(key="Device.Type", value=2, value_type="int")
```

### Float Entries

Sensitivity, acceleration, value parameters:

```python
TSIEntry(key="Assignment.0.Sensitivity", value=0.8, value_type="float")
```

## Common Patterns

### Multi-Layer Mappings

```python
mapping = ControllerMap(
    name="Multi-Layer S2",
    controller="S2 MK1",
    version="1.0.0",
    layers=["default", "shift", "fx"]
)

# Default layer (no modifier)
mapping.add_binding(ControlBinding(
    control="deck-a-play",
    gesture="press",
    command="Play/Pause",
    interaction="toggle"
))

# Shift layer (M1=1)
mapping.add_binding(ControlBinding(
    control="deck-a-play",
    gesture="press",
    command="Jump to Start",
    interaction="trigger",
    condition="M1=1"
))

# FX layer (M2=1)
mapping.add_binding(ControlBinding(
    control="deck-a-play",
    gesture="press",
    command="FX Unit 1 On",
    interaction="toggle",
    condition="M2=1"
))
```

### Sensitivity and Acceleration

```python
mapping.add_binding(ControlBinding(
    control="deck-a-jog",
    gesture="turn",
    command="Scratch",
    interaction="relative",
    sensitivity=0.75,
    acceleration=1.5
))
```

### MIDI Learn Integration

```python
# Import MIDI learned mapping from Traktor
midi_mapping = import_tsi(Path("midi-learned.tsi"))

# Modify and re-export
for binding in midi_mapping.bindings:
    if binding.control == "unknown-cc-20":
        binding.control = "deck-a-filter-knob"

export_tsi(midi_mapping, Path("cleaned-mapping.tsi"))
```

## Troubleshooting

### Parse Errors

**Issue**: `ValueError: Parse error: unexpected data`

**Solution**: TSI file may be corrupted or use an unsupported format version.

```python
# Validate before parsing
validator = TSIValidator()
is_valid, warnings = validator.validate(Path("mapping.tsi"))

if not is_valid:
    print("Cannot parse:", warnings)
```

### Empty Mappings

**Issue**: Parsed mapping has no bindings.

**Solution**: Check TSI structure and assignment sections.

```python
parser = TSIParser()
mapping = parser.parse(Path("mapping.tsi"))

# Inspect raw entries
for entry in parser.entries:
    if 'Assignment' in entry.key:
        print(f"{entry.key}: {entry.value}")
```

### Binary Encoding Issues

**Issue**: Garbled strings in parsed mapping.

**Solution**: Ensure UTF-8 encoding with error handling.

```python
# Parser uses 'ignore' error mode for robustness
# Check for decode issues in entries
for entry in parser.entries:
    if '\ufffd' in str(entry.value):  # Replacement character
        print(f"Encoding issue: {entry.key}")
```

### File Size Validation

**Issue**: TSI file unexpectedly small or large.

**Solution**: Validate file size before parsing.

```python
tsi_path = Path("mapping.tsi")
size = tsi_path.stat().st_size

if size < 100:
    print("Warning: TSI file is very small")
elif size > 1_000_000:
    print("Warning: TSI file is very large")
```

## Advanced Usage

### Custom Entry Generation

```python
compiler = TSICompiler()

# Add custom entries
compiler.entries.append(TSIEntry(
    key="Custom.Parameter",
    value="Custom Value",
    value_type="string"
))

data = compiler._serialize_entries()
```

### Filtering Assignments

```python
parser = TSIParser()
mapping = parser.parse(Path("large-mapping.tsi"))

# Filter bindings
filtered_mapping = ControllerMap(
    name=mapping.name,
    controller=mapping.controller,
    version=mapping.version
)

for binding in mapping.bindings:
    if "FX" in binding.command:
        filtered_mapping.add_binding(binding)

export_tsi(filtered_mapping, Path("fx-only.tsi"))
```

### Batch Conversion

```python
from pathlib import Path

tsi_dir = Path("mappings/tsi/")
json_dir = Path("mappings/json/")

for tsi_file in tsi_dir.glob("*.tsi"):
    # Import TSI
    mapping = import_tsi(tsi_file)
    
    # Export as JSON (via models)
    json_path = json_dir / f"{tsi_file.stem}.json"
    # (Use JSON serialization from mapping_editor.py)
```

## Technical Notes

### Traktor Version Compatibility

- TSI format has been relatively stable since Traktor Pro 2
- Version field indicates Traktor version compatibility
- Newer Traktor versions can import older TSI files
- Some features (Remix Decks, Stems) may not be in older TSI files

### MIDI Controller Identification

Traktor identifies controllers by:
- Device name string
- Vendor ID / Product ID (for USB MIDI)
- Port name (for generic MIDI)

Generic MIDI controllers use:
```
Device.Type: "Generic MIDI"
```

Native Instruments controllers use:
```
Device.Type: "Traktor Kontrol S2 MK1"
```

### Modifier Conditions

Modifiers (M1-M8) allow multi-layer mappings:

```
M1=1  -> Modifier 1 is active
M2=0  -> Modifier 2 is inactive
M3=1  -> Modifier 3 is active
```

Common usage:
- M1: Shift layer
- M2: FX layer
- M3-M8: Custom layers

### Assignment Order

Assignment order in TSI files matters:
- Earlier assignments can set modifiers
- Later assignments can use those modifiers
- Circular dependencies should be avoided

## Related Documentation

- `flyover_music_intelligence/controllers/models.py` - Data models
- `flyover_music_intelligence/controllers/compiler.py` - Compilation and validation
- `flyover_music_intelligence/controllers/MAPPING_EDITOR.md` - Visual editor
- `Cursor Docs/workflows/controller-mapping-studio.md` - Workflow guide
- `Cursor Docs/architecture/music-intelligence-architecture.md` - System architecture

## References

- Traktor Pro documentation: Native Instruments
- MIDI specification: MIDI Manufacturers Association
- Binary file formats: Little-endian integer encoding (IEEE 754)
