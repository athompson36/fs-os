from pathlib import Path
import sys

PKG = Path(__file__).resolve().parents[2] / "tools" / "music-intelligence"
sys.path.insert(0, str(PKG))

from flyover_music_intelligence.models.records import TrackRecord, TempoPoint
from flyover_music_intelligence.controllers.models import ControllerMap, ControlBinding
from flyover_music_intelligence.controllers.compiler import MappingValidator

def test_track_record_can_hold_dynamic_tempo_map():
    record = TrackRecord(path=Path("song.wav"), tempo_map=[TempoPoint(0, 120), TempoPoint(60, 123)])
    assert record.tempo_map[1].bpm == 123

def test_mapping_scaffold_validates_structurally():
    mapping = ControllerMap("test", "S2 MK1", "0.1", [ControlBinding("jog", "touch", "on", "fx3")])
    assert MappingValidator().validate(mapping) == []
