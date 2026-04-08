# Workflow: Studio One & Logic Pro templates from hardware inventory

## Objective

Create **repeatable DAW templates** (Studio One and Logic Pro) whose **MIDI ports, channels, and track layout** match Flyover’s **hardware inventory** and **`Cursor Docs/context/midi-device-layout.md`**.

## Constraint (why we use a generator + checklist)

- **Studio One** `.songtemplate` files are **not** publicly documented for safe programmatic authoring.
- **Logic Pro** “templates” are **normal project bundles** saved to the user template folder — same story: no supported flywheel API from this repo.

So Flyover Studio OS uses a **rig specification** (YAML) + **generator** that emits **Markdown checklists** and an optional **named-track MIDI skeleton**. You complete the final step **inside the DAW** (once per rig variant), then **Save as Template**.

## Preconditions

- `Cursor Docs/inventories/hardware-inventory.md` lists your gear with stable **`HW-xxx`** IDs.
- MIDI channel policy is current in `Cursor Docs/context/midi-device-layout.md`.
- Python 3.10+ available.

## Steps

### 1. Copy or edit a rig YAML

Location: `tools/daw-rig-generator/examples/`

- `full-desk.yaml` — large selection of IDs (trim to your session).
- `minimal-synths.yaml` — small example.

Set:

- `rig_name`, `description`
- `include_ids: [HW-011, HW-013, …]` from the inventory table
- Optional `layout_notes` (cabling, which inputs on Quantum, etc.)
- Optional `extra_midi_tracks` for one-off paths (e.g. GM drum import track on ch 10)

### 2. Run the generator

```bash
cd "…/Flyover Studio OS/tools/daw-rig-generator"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_daw_rig.py --spec examples/full-desk.yaml --out ../../generated-daw-rigs
```

### 3. (Optional) Import the MIDI skeleton

Open `rig-*-tracks.mid` in Studio One or Logic via **File → Import**.  
You get **empty tracks** whose **names** match the rig; reassign **MIDI output** and **channel** per the generated Markdown (import does not always preserve channel routing).

### 4. Build tracks in the DAW using the Markdown

Open:

- `*.studio-one-setup.md` for PreSonus workflow
- `*.logic-pro-setup.md` for Logic workflow

Create **External Instrument** / **External MIDI** tracks per table; set **device** and **MIDI channel** to match.

### 5. Save as template

- **Studio One:** **File → Save As Template…**
- **Logic Pro:** **File → Save as Template…** (saved under `~/Music/Audio Music Apps/Project Templates/`)

### 6. Version control

- Keep **YAML specs** and **generator output** in git if useful (`generated-daw-rigs/` is optional — add to repo or gitignore per preference).
- When inventory or MIDI layout changes, **re-run** the generator and refresh templates in the DAW.

## Rollback

- Delete generated files and template copies; restore previous template from Time Machine / backup if needed.

## Related

- `tools/daw-rig-generator/README.md`
- `Cursor Docs/context/midi-device-layout.md`
- `Cursor Docs/context/rules/08-workflows-templates-and-dashboard.md`
