# DAW rig generator — Studio One & Logic Pro

Studio One `.songtemplate` and Logic template projects are **proprietary**; this tool cannot write them directly. It **does** generate:

1. **Per-DAW Markdown checklists** — track names, MIDI channels, port hints aligned with `Cursor Docs/context/midi-device-layout.md` and `hw_profiles.py`.
2. **A Type-1 MIDI file** — empty tracks with **track names** you can import to quickly spawn similarly named tracks (optional).

## Setup

```bash
cd tools/daw-rig-generator
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python generate_daw_rig.py --spec examples/full-desk.yaml --out ../../generated-daw-rigs
```

Outputs (filename prefix `rig-<slug>` from `rig_name`, e.g. `rig-full-desk`):

- `*.studio-one-setup.md`
- `*.logic-pro-setup.md`
- `*-tracks.mid` (unless `--no-mid`)
- `*.rig-meta.json`

## Rig YAML fields

| Field | Required | Description |
|-------|----------|-------------|
| `rig_name` | yes | Human-readable name; used in filenames. |
| `description` | no | Shown at top of generated markdown. |
| `include_ids` | yes | List of `HW-xxx` from `Cursor Docs/inventories/hardware-inventory.md`. |
| `extra_midi_tracks` | no | List of `{ name, channel, port_hint?, notes? }` for gear not in inventory. |
| `include_plinky` | no | If true, adds Plinky ch 3 (same as HW-018). |
| `layout_notes` | no | Freeform cabling / session reminders. |

Selecting any **Joué overlay** ID (HW-004–HW-008) automatically includes **Joué Play** (HW-002) for MIDI purposes; overlays are not separate MIDI ports.

## Workflow doc

See **`Cursor Docs/workflows/daw-template-from-inventory.md`** for how to turn these packs into saved DAW templates.
