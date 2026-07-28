"""Tests for live conversation activation (disabled by default)."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dashboard_config import (
    VoiceAudioConfig,
    ConversationActivationController,
    DashboardController,
    create_default_config,
    DEFAULT_CONFIG,
)


def test_live_conversation_disabled_by_default():
    cfg = VoiceAudioConfig.from_dict({})
    assert cfg.live_conversation_enabled is False
    assert cfg.voice_enabled is False
    assert cfg.continuous_listening is False
    assert cfg.enabled_activation_modes() == []
    assert cfg.is_listening_allowed() is False


def test_default_config_file_has_live_off():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "voice-audio-config.json"
        cfg = create_default_config(path)
        loaded = json.loads(path.read_text())
        assert loaded["live_conversation_enabled"] is False
        assert cfg.live_conversation_enabled is False
        assert loaded["activation"]["push_to_talk"]["enabled"] is True
        assert loaded["activation"]["wake_name"]["enabled"] is False


def test_ptt_blocked_when_master_off():
    cfg = VoiceAudioConfig.from_dict({})
    act = ConversationActivationController(cfg)
    result = act.set_push_to_talk(True)
    assert result["ok"] is False
    assert result["ptt_active"] is False


def test_ptt_works_when_enabled():
    cfg = VoiceAudioConfig.from_dict({
        "live_conversation_enabled": True,
        "activation": {"push_to_talk": {"enabled": True}},
    })
    act = ConversationActivationController(cfg)
    result = act.set_push_to_talk(True)
    assert result["ok"] is True
    assert result["ptt_active"] is True
    assert result["listening"] is True
    act.set_push_to_talk(False)
    assert act.is_ptt_active is False


def test_midi_learn_and_trigger():
    cfg = VoiceAudioConfig.from_dict({"live_conversation_enabled": True})
    act = ConversationActivationController(cfg)
    act.arm_midi_learn(True)
    learned = act.ingest_midi_message({
        "type": "note",
        "channel": 2,
        "note_or_cc": 60,
        "value": 100,
        "port_name": "Test Port",
    })
    assert learned["learned"] is True
    assert learned["binding"]["note_or_cc"] == 60
    assert cfg.activation["midi"]["enabled"] is True
    assert cfg.activation["midi"]["learn_mode"] is False

    triggered = act.ingest_midi_message({
        "type": "note",
        "channel": 2,
        "note_or_cc": 60,
        "value": 90,
    })
    assert triggered["triggered"] is True


def test_dmx_learn_and_trigger():
    cfg = VoiceAudioConfig.from_dict({"live_conversation_enabled": True})
    act = ConversationActivationController(cfg)
    # Seed previous values
    act.ingest_dmx_frame({"universe": 1, "channels": {"5": 10}})
    act.arm_dmx_learn(True)
    learned = act.ingest_dmx_frame({"universe": 1, "channels": {"5": 200, "6": 20}})
    assert learned["learned"] is True
    assert learned["binding"]["channel"] == 5

    # Reset listening then trigger rising edge
    act.release_listening()
    act.ingest_dmx_frame({"universe": 1, "channels": {"5": 10}})
    trig = act.ingest_dmx_frame({"universe": 1, "channels": {"5": 200}})
    assert trig["triggered"] is True


def test_wake_name_enables_continuous_when_live_on():
    cfg = VoiceAudioConfig.from_dict({
        "live_conversation_enabled": True,
        "activation": {
            "wake_name": {"enabled": True, "name": "Atlas"},
            "push_to_talk": {"enabled": False},
        },
    })
    assert "wake_name" in cfg.enabled_activation_modes()
    assert cfg.wake_word == "Atlas"
    assert cfg.use_wake_word is True
    assert cfg.continuous_listening is True


def test_controller_toggle_off_clears_learn():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "cfg.json"
        ctrl = DashboardController(config_path=path)
        ctrl.toggle_live_conversation(True)
        ctrl.activation.arm_midi_learn(True)
        assert ctrl.config.activation["midi"]["learn_mode"] is True
        status = ctrl.toggle_live_conversation(False)
        assert status["live_conversation_enabled"] is False
        assert ctrl.config.activation["midi"]["learn_mode"] is False


def test_default_activation_keys_present():
    for key in ("wake_name", "push_to_talk", "keyboard_shortcut", "external_input", "midi", "dmx"):
        assert key in DEFAULT_CONFIG["activation"]
