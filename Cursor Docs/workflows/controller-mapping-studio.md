# Controller Mapping Studio workflow — Flyover Studio OS

Step-by-step procedure for creating, editing, validating, and compiling **controller mappings** for Traktor (and future: Rekordbox, Serato, Engine DJ).

## Purpose

Controller Mapping Studio provides:
- **Version-controlled mappings** — JSON is canonical; track changes in git
- **Visual editor** (Phase 3) — Drag-and-drop bindings, modifier layers, condition visualization
- **Validation** — Catch duplicate bindings, undefined modifiers, invalid commands
- **TSI compilation** (Phase 3) — Generate `.tsi` files from JSON specs + learned control IDs
- **Mapping history** — Compare versions, rollback, branch for experiments

---

## Prerequisites

- **Controller** — Physical device or spec (e.g., Traktor Kontrol S2 MK1)
- **JSON editor** or **Visual Mapping Studio** (Phase 3)
- **Reference TSI** (Phase 3) — Known-good `.tsi` export from Traktor for learning control IDs

---

## Phase 0 (MVP) — JSON Mapping Spec

**Current MVP:** Portable JSON spec for S2 MK1 transition mapping

### Step 1: Create mapping JSON

See example: `tools/music-intelligence/examples/s2-mk1-transition-map.json`

```json
{
  "name": "My S2 MK1 Mapping",
  "controller": "Traktor Kontrol S2 MK1",
  "traktor_version": "TBD",
  "layers": [
    {"name": "normal", "modifier": "M1=0"},
    {"name": "transition", "modifier": "M1=1"}
  ],
  "bindings": [
    {
      "control": "deck-b-sync",
      "gesture": "press",
      "command": "Modifier #1",
      "interaction": "toggle",
      "value": 1
    },
    {
      "control": "deck-b-jog-top",
      "gesture": "touch",
      "command": "FX Unit 3 On + FX Unit 4 On",
      "interaction": "hold",
      "condition": "M1=1"
    }
  ]
}
```

**Fields:**
- `control`: Physical control (button, knob, jog, fader, etc.)
- `gesture`: User action (press, release, rotate, touch, shift+press, etc.)
- `command`: Traktor command or modifier assignment
- `interaction`: Behavior (toggle, hold, relative, direct, momentary)
- `condition`: Modifier condition (e.g., "M1=1" = only active when Modifier 1 is on)
- `value`: Optional value for toggle/direct interactions
- `sensitivity`: For rotary/jog controls (1-100)
- `acceleration`: For rotary/jog controls (0-100)

### Step 2: Validate mapping

```python
from flyover_music_intelligence.controllers import ControllerMap, MappingValidator

# Load mapping from JSON
with open("my-s2-mapping.json") as f:
    data = json.load(f)

mapping = ControllerMap(
    name=data["name"],
    controller=data["controller"],
    version="1.0",
    bindings=[ControlBinding(**b) for b in data["bindings"]],
    layers=data["layers"]
)

# Validate
validator = MappingValidator()
warnings = validator.validate(mapping)

if warnings:
    print("Validation warnings:")
    for w in warnings:
        print(f"  - {w}")
else:
    print("Mapping is valid!")
```

### Step 3: Version control

```bash
# Add mapping to git
git add my-s2-mapping.json
git commit -m "Add S2 MK1 transition mapping v1.0"

# Branch for experiments
git checkout -b mapping/s2-fx-experiment
# Edit mapping JSON
git commit -am "Experiment: Swap FX3/FX4 for reverb/delay"
```

---

## Phase 3 — Visual Mapping Studio

**Future implementation:** Visual editor for controller mappings

### Step 1: Launch Visual Mapping Studio

```bash
# Launch web-based visual editor
flyover-music mapping-studio
```

**Opens browser UI at http://localhost:5050/mapping-studio**

### Step 2: Create or import mapping

**Option A: Create new mapping**
1. Select controller from dropdown (e.g., "Traktor Kontrol S2 MK1")
2. Name your mapping
3. Define modifier layers (e.g., "Normal", "Transition", "Loop Mode")

**Option B: Import existing JSON**
1. File → Import JSON
2. Select `my-s2-mapping.json`
3. Mapping loads into visual editor

### Step 3: Edit bindings visually

**Visual editor features:**
- **Controller diagram** — Interactive controller image with clickable controls
- **Binding inspector** — Edit command, interaction, condition for selected control
- **Layer switcher** — Toggle between modifier layers to see context-specific bindings
- **Conflict detection** — Highlight duplicate bindings or undefined modifiers
- **Command browser** — Searchable list of Traktor commands with descriptions

**Workflow:**
1. Click a control on controller diagram (e.g., "Deck B Jog")
2. Set gesture (e.g., "Touch")
3. Set command (e.g., "FX Unit 3 On")
4. Set interaction (e.g., "Hold")
5. Set condition (e.g., "M1=1" for transition layer)
6. Click "Add Binding"

### Step 4: Validate and export

1. **Validate:** Click "Validate" button; warnings appear in sidebar
2. **Export JSON:** File → Export JSON → Save as `my-s2-mapping-v2.json`
3. **Version control:** Commit to git

---

## Phase 3 — TSI Compilation

**Compile JSON spec to Traktor `.tsi` file**

### Step 1: Import reference TSI

Before you can compile, you need to **learn control IDs** from a known-good TSI export:

1. **In Traktor:** Open Controller Manager
2. **Export a working mapping:** File → Export → `s2-mk1-reference.tsi`
3. **Import to Mapping Studio:**

```python
from flyover_music_intelligence.controllers import TSICompiler

compiler = TSICompiler()
control_ids = compiler.learn_control_ids(Path("s2-mk1-reference.tsi"))

# control_ids now contains:
# {
#   "deck-b-jog": "0x1234",
#   "deck-b-sync": "0x5678",
#   ...
# }
```

**Why learn control IDs?**  
Traktor's `.tsi` format uses internal control IDs that vary by:
- Traktor version
- Controller firmware version
- Controller model

We cannot fabricate these IDs; we must learn them from a working export.

### Step 2: Compile JSON → TSI

```python
# Load JSON mapping
mapping = ControllerMap.from_json(Path("my-s2-mapping.json"))

# Compile to TSI using learned control IDs
compiler = TSICompiler(reference_tsi=Path("s2-mk1-reference.tsi"))
output = compiler.compile(mapping, output=Path("my-s2-mapping.tsi"))

print(f"Compiled TSI: {output}")
```

### Step 3: Validate compiled TSI

```python
# Validate compiled TSI against reference structure
warnings = compiler.validate_tsi(Path("my-s2-mapping.tsi"))

if warnings:
    print("TSI validation warnings:")
    for w in warnings:
        print(f"  - {w}")
else:
    print("Compiled TSI is valid!")
```

### Step 4: Import to Traktor and test

1. **In Traktor:** Controller Manager → File → Import → Select `my-s2-mapping.tsi`
2. **Activate mapping:** Check "Enabled" box
3. **Test on controller:** Verify all bindings work as expected
4. **Iterate:** If issues found, edit JSON → recompile → re-import

---

## Mapping history and comparison

### Compare two mapping versions

```bash
# Visual diff in Mapping Studio
flyover-music mapping diff my-s2-mapping-v1.json my-s2-mapping-v2.json
```

**Output:**
- Added bindings (green)
- Removed bindings (red)
- Modified bindings (yellow)
- Layer changes
- Command changes

### Rollback to previous version

```bash
# Git-based rollback
git checkout mapping/main -- my-s2-mapping.json
git commit -m "Rollback to stable v1.0 mapping"
```

---

## Safety boundaries

- **JSON is canonical** — `.tsi` files are generated exports, not source of truth
- **No fabricated control IDs** — TSI compilation requires learned IDs from reference export
- **Version control** — All mapping changes tracked in git
- **Validation before compilation** — Catch errors before generating TSI
- **Test before live use** — Always test compiled TSI in Traktor before using in performance

---

## Troubleshooting

### TSI compilation fails

**Error:** "Unknown control ID for 'deck-b-jog'"

**Solution:** Control ID not in learned reference. Options:
1. Re-export reference TSI from Traktor (ensure all controls are used in reference mapping)
2. Update control name in JSON to match reference TSI
3. Add missing control manually to control ID map

### Mapping works in JSON validator but fails in Traktor

**Possible causes:**
- Command string typo (Traktor doesn't recognize command)
- Modifier logic error (condition never true)
- Control ID mismatch (learned IDs don't match your controller firmware)

**Solution:** Import reference TSI to Mapping Studio, compare command strings and control IDs.

### Visual Mapping Studio won't launch

**Phase 3 feature:** Not yet implemented. Use JSON editor (VS Code, etc.) with JSON schema validation.

---

## Related documentation

- **Music Intelligence architecture:** `Cursor Docs/architecture/music-intelligence-architecture.md`
- **Roadmap:** `Cursor Docs/roadmaps/music-intelligence-roadmap.md` (Phase 3: Collection and performance integration)
- **Controller models:** `tools/music-intelligence/flyover_music_intelligence/controllers/models.py`
- **TSI compiler:** `tools/music-intelligence/flyover_music_intelligence/controllers/compiler.py`
- **Example mapping:** `tools/music-intelligence/examples/s2-mk1-transition-map.json`
- **JSON schema:** `tools/music-intelligence/flyover_music_intelligence/schemas/controller-mapping.schema.json`

---

*This workflow supports Session Prep and performance modes. Version-controlled mappings enable experimentation without losing stable configurations.*
