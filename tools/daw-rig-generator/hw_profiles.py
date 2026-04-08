"""
Maps hardware inventory IDs (HW-xxx) to DAW template hints.
Channels follow Cursor Docs/context/midi-device-layout.md (studio-wide scheme).
"""

JOUE_OVERLAY_IDS = frozenset({"HW-004", "HW-005", "HW-006", "HW-007", "HW-008"})
JOUE_BOARD_ID = "HW-002"
SKIP_STANDALONE_MIDI_TRACK = frozenset({"HW-003"})  # Pro Option — software unlock only

EQUIPMENT_PROFILES = {
    "HW-001": {
        "label": "Zynthian V4",
        "midi_tracks": [],
        "notes": "Audio: patch Quantum inputs. MIDI: usually BSP DIN → Zynthian (ch 11–13). If HW-012 is in this rig, BSP USB tracks cover the same channels for DAW sequencing.",
    },
    "HW-002": {
        "label": "Joué Play",
        "midi_tracks": [
            {
                "name": "Joué Play (overlay ch 4–8)",
                "channel": 4,
                "port_hint": "Joue Play",
                "notes": "Keys=4, Piano=5, Guitar=6, Drum=7, Audio=8 — one overlay at a time; match Joué Editor preset.",
            },
        ],
    },
    "HW-009": {
        "label": "Maschine Studio",
        "midi_tracks": [],
        "studio_one": {
            "type": "instrument",
            "plugin": "Maschine 3",
            "notes": "Instrument track → Maschine 3; route MIDI to external synths from Sounds as needed.",
        },
        "logic": {
            "type": "software_instrument",
            "plugin": "Maschine 3 (AU)",
            "notes": "Use Maschine as plug-in; external MIDI from Maschine or separate tracks.",
        },
    },
    "HW-010": {
        "label": "FaderPort 16",
        "midi_tracks": [],
        "studio_one": {
            "type": "control_surface",
            "notes": "Studio → Options → External Devices → PreSonus FaderPort 16 (HUI/MCU). No musical MIDI.",
        },
        "logic": {
            "type": "control_surface",
            "notes": "Configure in Logic Control Surfaces if using MCU mode; confirm PreSonus compatibility.",
        },
    },
    "HW-011": {
        "label": "Behringer Poly D",
        "midi_tracks": [{"name": "Poly D", "channel": 1, "port_hint": "Poly D"}],
    },
    "HW-012": {
        "label": "Arturia Beatstep Pro",
        "midi_tracks": [
            {"name": "BSP Seq 1", "channel": 11, "port_hint": "Arturia BeatStep Pro"},
            {"name": "BSP Seq 2", "channel": 12, "port_hint": "Arturia BeatStep Pro"},
            {"name": "BSP Drums", "channel": 13, "port_hint": "Arturia BeatStep Pro"},
        ],
        "notes": "DIN duplicates USB by default — filter in DAW if double-firing.",
    },
    "HW-013": {
        "label": "Arturia MicroFreak",
        "midi_tracks": [{"name": "MicroFreak", "channel": 2, "port_hint": "Arturia MicroFreak"}],
    },
    "HW-014": {
        "label": "Roland UM-1",
        "midi_tracks": [],
        "notes": "Interface for VFX-SD — pair with HW-017 in template docs.",
    },
    "HW-015": {
        "label": "PreSonus Quantum",
        "midi_tracks": [],
        "notes": "Set as audio I/O; enable MIDI for HeadRush path.",
    },
    "HW-016": {
        "label": "HeadRush Core",
        "midi_tracks": [
            {
                "name": "HeadRush Core (PC/CC)",
                "channel": 15,
                "port_hint": "Quantum MIDI (or system aggregate)",
            }
        ],
        "notes": "PC/CC via Quantum MIDI Out → Core DIN. Audio to interface inputs.",
    },
    "HW-017": {
        "label": "Ensoniq VFX-SD",
        "midi_tracks": [{"name": "VFX-SD", "channel": 9, "port_hint": "UM-1"}],
        "notes": "Multitimbral: extra layers may use ch 10–12 per midi-device-layout.md.",
    },
    "HW-018": {
        "label": "Plinky",
        "midi_tracks": [{"name": "Plinky", "channel": 3, "port_hint": "Plinky"}],
    },
}

# Legacy YAML flag `include_plinky: true` (same as HW-018)
PLINKY_SUGGESTION = {
    "name": "Plinky",
    "channel": 3,
    "port_hint": "Plinky",
    "notes": "Same as HW-018 in hardware-inventory.md.",
}
