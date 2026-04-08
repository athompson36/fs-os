#!/usr/bin/env python3
"""
Build Studio One + Logic Pro setup packs from a rig YAML and Flyover inventories.

Native .songtemplate / Logic template bundles are proprietary; this tool outputs:
  - Markdown checklists (track names, MIDI port hints, channels)
  - Optional Type-1 MIDI file with empty named tracks (import to seed track names)

Usage:
  cd tools/daw-rig-generator
  pip install -r requirements.txt
  python generate_daw_rig.py --spec examples/full-desk.yaml --out ../../generated-daw-rigs
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

from hw_profiles import (
    EQUIPMENT_PROFILES,
    JOUE_OVERLAY_IDS,
    JOUE_BOARD_ID,
    PLINKY_SUGGESTION,
    SKIP_STANDALONE_MIDI_TRACK,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def parse_inventory(path: Path) -> dict[str, dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 3:
        return {}
    headers = [h.strip() for h in lines[0].split("|")[1:-1]]
    rows = {}
    for line in lines[2:]:
        if re.match(r"^\|\s*-+", line):
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) != len(headers):
            continue
        row = dict(zip(headers, cells))
        rid = row.get("ID", "").strip()
        if rid.startswith("HW-"):
            rows[rid] = row
    return rows


def normalize_include_ids(raw: list) -> set[str]:
    ids = set(str(x).strip() for x in raw)
    if ids & JOUE_OVERLAY_IDS and JOUE_BOARD_ID not in ids:
        ids.add(JOUE_BOARD_ID)
    ids -= JOUE_OVERLAY_IDS
    ids -= SKIP_STANDALONE_MIDI_TRACK
    return ids


def collect_midi_tracks(include_ids: set[str], extras: list) -> list[dict]:
    seen = set()
    tracks: list[dict] = []

    def add_tracks(tlist: list[dict], source: str):
        for t in tlist:
            key = (t["name"], t.get("channel"), t.get("port_hint"))
            if key in seen:
                continue
            seen.add(key)
            tracks.append({**t, "source": source})

    for hid in sorted(include_ids):
        prof = EQUIPMENT_PROFILES.get(hid)
        if not prof:
            continue
        for t in prof.get("midi_tracks") or []:
            add_tracks([t], hid)

    for ex in extras or []:
        add_tracks(
            [
                {
                    "name": ex["name"],
                    "channel": int(ex["channel"]),
                    "port_hint": ex.get("port_hint", ""),
                    "notes": ex.get("notes", ""),
                }
            ],
            "extra",
        )

    return tracks


def build_markdown(
    rig_name: str,
    description: str,
    include_ids: set[str],
    inventory: dict[str, dict],
    tracks: list[dict],
    spec: dict,
) -> tuple[str, str]:
    """Returns (studio_one_md, logic_md)."""
    inv_lines = []
    for hid in sorted(include_ids):
        row = inventory.get(hid, {})
        if not row:
            inv_lines.append(f"- **{hid}** _(not found in hardware-inventory.md)_")
            continue
        model = row.get("Model / item", "?")
        mfr = row.get("Manufacturer", "")
        inv_lines.append(f"- **{hid}** — {mfr} **{model}** — {row.get('Role', '')[:120]}")

    track_table = "| Track name | MIDI ch | Port hint | Notes |\n|------------|---------|-----------|-------|\n"
    for t in tracks:
        notes = t.get("notes", "") or ""
        track_table += f"| {t['name']} | {t.get('channel', '—')} | {t.get('port_hint', '')} | {notes} |\n"

    common_header = f"""# {rig_name}

Generated **{datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}** from Flyover Studio OS rig spec.

{description or "*No description.*"}

## Selected inventory

{chr(10).join(inv_lines) if inv_lines else "*None.*"}

## MIDI tracks (import `.mid` or create manually)

{track_table}

"""

    so_specific = f"""## Studio One — build template

1. **New Song** → empty or minimal template.
2. For each **External Instrument** row above: Add **Instrument** → **External Instrument** on the **Instrument** tab; set **MIDI Out** device to the port hint (macOS **Audio MIDI Setup** names may differ slightly).
3. Set **MIDI channel** per track (Inspector → track channel or instrument dialog).
4. **Maschine**: Instrument track with **Maschine 3** if HW-009 selected.
5. **FaderPort 16**: **Studio One → Options → External Devices** — add **PreSonus FaderPort 16** (HUI/MCU); not a MIDI instrument track.
6. **HeadRush / Quantum MIDI**: use MIDI track routed to **Quantum** MIDI output, channel **15**, for PC/CC only.
7. **Zynthian**: if only HW-001 (no BSP in this rig), MIDI may be DIN-only off-host — add tracks only if BSP or Zynthian USB is on this Mac.
8. Save: **File → Save As Template…**

Canonical MIDI map: `Cursor Docs/context/midi-device-layout.md`

"""

    logic_specific = f"""## Logic Pro — build template

1. **New Project** → empty; add tracks to match table.
2. **External MIDI** track per hardware synth: **MIDI Destination** = port hint; set **MIDI channel** in Track inspector.
3. **Software instrument** for **Maschine 3** if HW-009 selected.
4. **Control surfaces**: **Logic Pro → Control Surfaces → Setup…** for FaderPort if using MCU mode (HW-010).
5. **HeadRush**: External MIDI (or MIDI instrument) to interface MIDI port, **ch 15** for PC/CC.
6. Optional: **Mix → I/O Labels** to match Quantum / HeadRush / synth names.
7. **File → Save as Template…** → `~/Music/Audio Music Apps/Project Templates/`

Canonical MIDI map: `Cursor Docs/context/midi-device-layout.md`

"""

    extra_notes = spec.get("layout_notes") or ""
    if extra_notes:
        common_footer = f"\n## Layout / session notes (from spec)\n\n{extra_notes}\n"
    else:
        common_footer = ""

    for hid in sorted(include_ids):
        prof = EQUIPMENT_PROFILES.get(hid, {})
        n = prof.get("notes")
        if n and hid == "HW-012":
            common_footer += f"\n### BSP note\n\n{n}\n"

    zynth = include_ids & {"HW-001"}
    bsp = include_ids & {"HW-012"}
    if zynth and not bsp:
        common_footer += """
### Zynthian without Beatstep Pro in this rig

MIDI to Zynthian is often **DIN from BSP** (off-computer). If neither BSP nor Zynthian USB is on this Mac, skip Zynthian MIDI tracks or add them when you connect USB.

"""

    return (
        common_header + so_specific + common_footer,
        common_header + logic_specific + common_footer,
    )


def _ascii_track_name(name: str) -> str:
    """MIDI file meta track_name is latin-1 in practice; strip non-ASCII."""
    return name.encode("ascii", "replace").decode("ascii")[:120]


def write_mid(tracks: list[dict], path: Path) -> None:
    from mido import MetaMessage, MidiFile, MidiTrack

    mid = MidiFile(type=1, ticks_per_beat=480)
    for t in tracks:
        tr = MidiTrack()
        name = _ascii_track_name(t["name"])
        tr.append(MetaMessage("track_name", name=name, time=0))
        tr.append(MetaMessage("end_of_track", time=0))
        mid.tracks.append(tr)
    mid.save(str(path))


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate DAW rig packs from YAML")
    ap.add_argument("--spec", type=Path, required=True, help="Rig YAML path")
    ap.add_argument("--out", type=Path, required=True, help="Output directory")
    ap.add_argument("--no-mid", action="store_true", help="Skip MIDI skeleton file")
    args = ap.parse_args()

    spec = yaml.safe_load(args.spec.read_text(encoding="utf-8"))
    rig_name = spec.get("rig_name", "Flyover Rig")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", rig_name).strip("-").lower() or "rig"

    include_ids = normalize_include_ids(spec.get("include_ids") or [])
    extras = list(spec.get("extra_midi_tracks") or [])
    if spec.get("include_plinky"):
        extras.append(PLINKY_SUGGESTION)

    inv_path = REPO_ROOT / "Cursor Docs" / "inventories" / "hardware-inventory.md"
    inventory = parse_inventory(inv_path)

    tracks = collect_midi_tracks(include_ids, extras)
    so_md, logic_md = build_markdown(
        rig_name, spec.get("description", ""), include_ids, inventory, tracks, spec
    )

    args.out.mkdir(parents=True, exist_ok=True)
    base = args.out / f"rig-{slug}"
    (base.with_suffix(".studio-one-setup.md")).write_text(so_md, encoding="utf-8")
    (base.with_suffix(".logic-pro-setup.md")).write_text(logic_md, encoding="utf-8")

    if not args.no_mid and tracks:
        write_mid(tracks, base.parent / f"{base.name}-tracks.mid")

    meta = {
        "rig_name": rig_name,
        "include_ids": sorted(include_ids),
        "track_count": len(tracks),
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_spec": str(args.spec.resolve()),
    }
    import json

    (base.with_suffix(".rig-meta.json")).write_text(
        json.dumps(meta, indent=2), encoding="utf-8"
    )

    print(f"Wrote: {base.with_suffix('.studio-one-setup.md')}")
    print(f"Wrote: {base.with_suffix('.logic-pro-setup.md')}")
    if not args.no_mid and tracks:
        print(f"Wrote: {base.parent / (base.name + '-tracks.mid')}")
    print(f"Wrote: {base.with_suffix('.rig-meta.json')}")


if __name__ == "__main__":
    main()
