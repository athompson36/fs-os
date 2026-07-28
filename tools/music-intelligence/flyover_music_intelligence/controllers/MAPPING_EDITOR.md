# Visual Controller Mapping Editor

Web-based UI for creating and managing Traktor controller mappings.

## Features

- **Interactive Controller Diagram**: Click controls to select them for binding
- **Binding Inspector Panel**: Configure gesture, command, interaction, and conditions
- **Layer Management**: Create and switch between modifier-based layers (e.g., Shift, FX)
- **Real-Time Validation**: Detect binding conflicts and missing required mappings
- **Visual Feedback**: Bound controls are highlighted, selected control is marked
- **Import/Export**: Load and save mappings as JSON files
- **Conflict Detection**: Warns about duplicate bindings and invalid configurations

## Usage

### Starting the Editor

```bash
# From the tools/music-intelligence directory
python -m flyover_music_intelligence.controllers.mapping_editor

# Or after installation
flyover-mapping-editor

# Custom host/port
flyover-mapping-editor --host 0.0.0.0 --port 8080
```

The editor will open at `http://localhost:5050`

### Workflow

1. **Create New Mapping**
   - Click "New" in the header
   - Enter mapping name, controller ID, and version
   - Click "Create"

2. **Select Control**
   - Click any control in the controller diagram
   - The Binding Inspector will activate for that control

3. **Configure Binding**
   - Select gesture type (press, hold, turn, slide, touch)
   - Choose Traktor command from dropdown
   - Set interaction mode (toggle, hold, direct, relative)
   - Optionally add condition (e.g., `M1=1` for Shift layer)
   - Click "Save Binding"

4. **Add Layers**
   - Click "Add Layer" in the left panel
   - Enter modifier condition (e.g., `M1=1`, `M2=1`)
   - Switch between layers to configure different binding sets

5. **Validate Mapping**
   - Click "Validate" in header
   - Review warnings in right panel
   - Fix any conflicts or missing bindings

6. **Save Mapping**
   - Click "Save" in header
   - Enter filepath (e.g., `mappings/s2-mk1-custom.json`)
   - Mapping is saved with automatic backup

### Keyboard Shortcuts

- `Ctrl+N`: New mapping
- `Ctrl+O`: Open mapping
- `Ctrl+S`: Save mapping
- `Ctrl+V`: Validate mapping
- `Delete`: Delete selected binding

## Controller Diagrams

The editor includes basic diagrams for common controllers:

- Traktor Kontrol S2 MK1
- Traktor Kontrol S4 MK3 (basic)

Custom controller diagrams can be added by:

1. Creating an SVG representation
2. Adding control elements with `data-control` and `data-type` attributes
3. Placing the SVG in the controller diagram area

### SVG Control Element Format

```html
<g class="control-element" data-control="deck-a-sync" data-type="button">
    <circle cx="150" cy="150" r="20" fill="#555"/>
    <text class="control-label" x="150" y="185" text-anchor="middle">SYNC A</text>
</g>
```

## API Endpoints

The editor exposes a REST API for programmatic access:

### GET `/api/mapping`
Get current loaded mapping

### POST `/api/mapping`
Create new mapping

**Request:**
```json
{
  "name": "My Custom Mapping",
  "controller": "s2-mk1",
  "version": "1.0.0",
  "layers": ["default"]
}
```

### POST `/api/mapping/load`
Load mapping from file

**Request:**
```json
{
  "filepath": "mappings/s2-mk1.json"
}
```

### POST `/api/mapping/save`
Save mapping to file

**Request:**
```json
{
  "filepath": "mappings/s2-mk1-custom.json"
}
```

### POST `/api/binding`
Add or update binding

**Request:**
```json
{
  "control": "deck-a-sync",
  "gesture": "press",
  "command": "Sync",
  "interaction": "toggle",
  "condition": null
}
```

### DELETE `/api/binding`
Delete binding

**Request:**
```json
{
  "control": "deck-a-sync",
  "gesture": "press",
  "condition": null
}
```

### POST `/api/validate`
Validate current mapping

**Response:**
```json
{
  "valid": true,
  "warnings": []
}
```

### GET `/api/controllers`
List available controller definitions

### GET `/api/commands`
List available Traktor commands by category

## Validation Rules

The editor performs real-time validation:

1. **Duplicate Bindings**: Same control + gesture + condition
2. **Missing Commands**: Bindings without assigned commands
3. **Invalid Conditions**: Malformed modifier conditions
4. **Layer Conflicts**: Overlapping layer definitions
5. **Gesture Mismatches**: Incompatible gesture/control-type pairs

## Layers and Modifiers

Layers allow multiple binding sets per control using modifier conditions:

- **Default Layer**: No condition (always active)
- **Modifier Layers**: Activated by condition (e.g., `M1=1` when Shift is held)

Example multi-layer setup:

```json
{
  "layers": ["default", "shift", "fx"],
  "bindings": [
    {
      "control": "deck-a-play",
      "gesture": "press",
      "command": "Play/Pause",
      "interaction": "toggle",
      "condition": null
    },
    {
      "control": "deck-a-play",
      "gesture": "press",
      "command": "Jump to Start",
      "interaction": "trigger",
      "condition": "M1=1"
    }
  ]
}
```

In this example:
- Normal press: Play/Pause
- Shift + press: Jump to Start

## Future Enhancements (Phase 3+)

- **TSI Compilation**: Export to Traktor `.tsi` format
- **TSI Import**: Load existing Traktor mappings
- **MIDI Learn**: Capture MIDI messages from controller
- **Mapping Templates**: Pre-built starting points
- **Undo/Redo**: Mapping history and rollback
- **Collaborative Editing**: Share mappings with team
- **Visual Diff**: Compare two mappings side-by-side

## Technical Details

- **Framework**: Flask (backend), vanilla JavaScript (frontend)
- **Storage**: JSON files (portable, version-controllable)
- **Validation**: Python backend + JavaScript frontend
- **State Management**: RESTful API with in-memory state
- **UI**: Modern dark theme optimized for studio environments

## Related Documentation

- `flyover_music_intelligence/controllers/models.py` - Data models
- `flyover_music_intelligence/controllers/compiler.py` - Validation logic
- `Cursor Docs/workflows/controller-mapping-studio.md` - Workflow guide
- `Cursor Docs/architecture/music-intelligence-architecture.md` - System architecture
