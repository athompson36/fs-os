"""Dashboard configuration for voice and audio interaction.

Live conversation mode is DISABLED by default. Activation requires an
explicit mode: wake name, push-to-talk, keyboard shortcut, external
input device, MIDI (with learn), or DMX (with learn).
"""
from __future__ import annotations

from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Any, Optional
import json
import copy


# ---------------------------------------------------------------------------
# Defaults — live conversation OFF
# ---------------------------------------------------------------------------

DEFAULT_CONFIG: dict[str, Any] = {
    # Master switches (all off by default)
    "live_conversation_enabled": False,
    "voice_enabled": False,
    "audio_capture_enabled": False,

    # Activation modes (which triggers may start listening)
    "activation": {
        "wake_name": {
            "enabled": False,
            "name": "Studio",
            "require_exact": False,
            "description": "Natural conversation when the agent hears the selected name",
        },
        "push_to_talk": {
            "enabled": True,
            "hold_to_talk": True,
            "description": "Hold the dashboard Push-to-Talk button to speak",
        },
        "keyboard_shortcut": {
            "enabled": False,
            "shortcut": "Ctrl+Shift+Space",
            "hold_to_talk": True,
            "description": "Keyboard shortcut to talk (hold or toggle)",
        },
        "external_input": {
            "enabled": False,
            "device_type": "none",
            # none | footswitch | streamdeck | gamepad | hid_button | custom
            "device_id": "",
            "button_index": 0,
            "description": "Common external controllers (footswitch, Stream Deck, gamepad, HID)",
        },
        "midi": {
            "enabled": False,
            "learn_mode": False,
            "binding": None,
            # binding: { type: note|cc|pc, channel, note_or_cc, value_min, value_max, port_name }
            "description": "MIDI note/CC/PC with MIDI Learn",
        },
        "dmx": {
            "enabled": False,
            "learn_mode": False,
            "binding": None,
            # binding: { universe, channel, threshold, rising_edge }
            "description": "DMX channel trigger with Learn",
        },
    },

    # Audio / engines
    "audio_source": "microphone",
    "stt_engine": "google",
    "tts_engine": "pyttsx3",
    "preferred_voice": None,
    "microphone_device": None,
    "output_device": None,

    # Session preferences
    "save_recordings": True,
    "save_conversations": True,
    "personalized_feedback": True,
    "real_time_analysis": True,
    "feedback_verbosity": "normal",

    # Deprecated aliases kept for load compatibility
    "use_wake_word": False,
    "wake_word": "Studio",
    "continuous_listening": False,
}

EXTERNAL_DEVICE_TYPES = [
    {"id": "none", "label": "None"},
    {"id": "footswitch", "label": "USB / MIDI Footswitch"},
    {"id": "streamdeck", "label": "Elgato Stream Deck"},
    {"id": "gamepad", "label": "Gamepad / Controller"},
    {"id": "hid_button", "label": "Generic HID Button"},
    {"id": "custom", "label": "Custom Device ID"},
]

ACTIVATION_MODE_ORDER = [
    "wake_name",
    "push_to_talk",
    "keyboard_shortcut",
    "external_input",
    "midi",
    "dmx",
]


def _deep_merge(base: dict, override: dict) -> dict:
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


@dataclass
class MidiBinding:
    """Learned MIDI trigger binding."""
    type: str = "note"  # note | cc | pc
    channel: int = 1
    note_or_cc: int = 0
    value_min: int = 64
    value_max: int = 127
    port_name: str = ""

    def matches(self, msg: dict) -> bool:
        if msg.get("type") != self.type:
            return False
        if int(msg.get("channel", 0)) != int(self.channel):
            return False
        if int(msg.get("note_or_cc", -1)) != int(self.note_or_cc):
            return False
        value = int(msg.get("value", 127))
        return self.value_min <= value <= self.value_max

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> Optional["MidiBinding"]:
        if not data:
            return None
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class DmxBinding:
    """Learned DMX trigger binding."""
    universe: int = 1
    channel: int = 1
    threshold: int = 128
    rising_edge: bool = True

    def matches(self, frame: dict, previous_value: int = 0) -> bool:
        if int(frame.get("universe", 0)) != int(self.universe):
            return False
        channels = frame.get("channels") or {}
        value = int(channels.get(str(self.channel), channels.get(self.channel, 0)))
        if self.rising_edge:
            return previous_value < self.threshold <= value
        return value >= self.threshold

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> Optional["DmxBinding"]:
        if not data:
            return None
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class VoiceAudioConfig:
    """Configuration for voice and audio interaction.

    Live conversation is disabled by default. Enable via Settings and choose
    one or more activation modes.
    """
    live_conversation_enabled: bool = False
    voice_enabled: bool = False
    audio_capture_enabled: bool = False
    activation: dict = field(default_factory=lambda: copy.deepcopy(DEFAULT_CONFIG["activation"]))
    audio_source: str = "microphone"
    stt_engine: str = "google"
    tts_engine: str = "pyttsx3"
    preferred_voice: Optional[str] = None
    microphone_device: Optional[int] = None
    output_device: Optional[int] = None
    save_recordings: bool = True
    save_conversations: bool = True
    personalized_feedback: bool = True
    real_time_analysis: bool = True
    feedback_verbosity: str = "normal"
    # Legacy fields (synced from activation.wake_name)
    use_wake_word: bool = False
    wake_word: str = "Studio"
    continuous_listening: bool = False

    @classmethod
    def from_dict(cls, data: dict) -> "VoiceAudioConfig":
        merged = _deep_merge(DEFAULT_CONFIG, data or {})
        # Sync legacy wake fields from activation
        wake = merged.get("activation", {}).get("wake_name", {})
        if wake:
            merged["use_wake_word"] = bool(wake.get("enabled", False))
            merged["wake_word"] = wake.get("name") or merged.get("wake_word", "Studio")
        # continuous listening only when live conversation + wake name
        merged["continuous_listening"] = bool(
            merged.get("live_conversation_enabled")
            and wake.get("enabled")
        )
        # voice_enabled follows live conversation master
        if not merged.get("live_conversation_enabled"):
            merged["voice_enabled"] = False
            # Clear learn modes when master is off
            act = merged.get("activation", {})
            for key in ("midi", "dmx"):
                if key in act and isinstance(act[key], dict):
                    act[key]["learn_mode"] = False

        known = {f.name for f in cls.__dataclass_fields__.values()}
        return cls(**{k: v for k, v in merged.items() if k in known})

    @staticmethod
    def load(filepath: Path) -> "VoiceAudioConfig":
        if not filepath.exists():
            return VoiceAudioConfig.from_dict({})
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return VoiceAudioConfig.from_dict(data)

    def to_dict(self) -> dict:
        data = {
            "live_conversation_enabled": self.live_conversation_enabled,
            "voice_enabled": self.voice_enabled,
            "audio_capture_enabled": self.audio_capture_enabled,
            "activation": copy.deepcopy(self.activation),
            "audio_source": self.audio_source,
            "stt_engine": self.stt_engine,
            "tts_engine": self.tts_engine,
            "preferred_voice": self.preferred_voice,
            "microphone_device": self.microphone_device,
            "output_device": self.output_device,
            "save_recordings": self.save_recordings,
            "save_conversations": self.save_conversations,
            "personalized_feedback": self.personalized_feedback,
            "real_time_analysis": self.real_time_analysis,
            "feedback_verbosity": self.feedback_verbosity,
            "use_wake_word": self.use_wake_word,
            "wake_word": self.wake_word,
            "continuous_listening": self.continuous_listening,
        }
        return data

    def save(self, filepath: Path) -> None:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    def is_listening_allowed(self) -> bool:
        """True only when master switch is on and at least one mode is enabled."""
        if not self.live_conversation_enabled:
            return False
        for mode in ACTIVATION_MODE_ORDER:
            cfg = self.activation.get(mode) or {}
            if cfg.get("enabled"):
                return True
        return False

    def enabled_activation_modes(self) -> list[str]:
        if not self.live_conversation_enabled:
            return []
        return [
            mode for mode in ACTIVATION_MODE_ORDER
            if (self.activation.get(mode) or {}).get("enabled")
        ]

    def get_midi_binding(self) -> Optional[MidiBinding]:
        raw = (self.activation.get("midi") or {}).get("binding")
        return MidiBinding.from_dict(raw)

    def get_dmx_binding(self) -> Optional[DmxBinding]:
        raw = (self.activation.get("dmx") or {}).get("binding")
        return DmxBinding.from_dict(raw)

    def set_midi_binding(self, binding: Optional[dict | MidiBinding]) -> None:
        midi = self.activation.setdefault("midi", copy.deepcopy(DEFAULT_CONFIG["activation"]["midi"]))
        if isinstance(binding, MidiBinding):
            midi["binding"] = binding.to_dict()
        else:
            midi["binding"] = binding
        midi["learn_mode"] = False
        midi["enabled"] = True

    def set_dmx_binding(self, binding: Optional[dict | DmxBinding]) -> None:
        dmx = self.activation.setdefault("dmx", copy.deepcopy(DEFAULT_CONFIG["activation"]["dmx"]))
        if isinstance(binding, DmxBinding):
            dmx["binding"] = binding.to_dict()
        else:
            dmx["binding"] = binding
        dmx["learn_mode"] = False
        dmx["enabled"] = True


class ConversationActivationController:
    """Runtime helper for push-to-talk, MIDI learn, and DMX learn."""

    def __init__(self, config: VoiceAudioConfig):
        self.config = config
        self._ptt_active = False
        self._listening = False
        self._last_dmx_values: dict[tuple[int, int], int] = {}
        self._midi_learn_armed = False
        self._dmx_learn_armed = False

    @property
    def is_ptt_active(self) -> bool:
        return self._ptt_active

    @property
    def is_listening(self) -> bool:
        return self._listening

    def status(self) -> dict:
        return {
            "live_conversation_enabled": self.config.live_conversation_enabled,
            "listening_allowed": self.config.is_listening_allowed(),
            "enabled_modes": self.config.enabled_activation_modes(),
            "ptt_active": self._ptt_active,
            "listening": self._listening,
            "midi_learn_armed": self._midi_learn_armed
                or bool((self.config.activation.get("midi") or {}).get("learn_mode")),
            "dmx_learn_armed": self._dmx_learn_armed
                or bool((self.config.activation.get("dmx") or {}).get("learn_mode")),
            "midi_binding": (self.config.activation.get("midi") or {}).get("binding"),
            "dmx_binding": (self.config.activation.get("dmx") or {}).get("binding"),
            "wake_name": (self.config.activation.get("wake_name") or {}).get("name"),
            "keyboard_shortcut": (self.config.activation.get("keyboard_shortcut") or {}).get("shortcut"),
        }

    def set_push_to_talk(self, active: bool) -> dict:
        """Dashboard UI push-to-talk press/release."""
        ptt = self.config.activation.get("push_to_talk") or {}
        if not self.config.live_conversation_enabled or not ptt.get("enabled"):
            self._ptt_active = False
            self._listening = False
            return {
                "ok": False,
                "error": "Push-to-talk is disabled. Enable Live Conversation and Push-to-Talk in Settings.",
                **self.status(),
            }
        self._ptt_active = bool(active)
        self._listening = self._ptt_active
        return {"ok": True, **self.status()}

    def arm_midi_learn(self, armed: bool = True) -> dict:
        if not self.config.live_conversation_enabled:
            return {"ok": False, "error": "Enable Live Conversation first.", **self.status()}
        midi = self.config.activation.setdefault("midi", copy.deepcopy(DEFAULT_CONFIG["activation"]["midi"]))
        midi["learn_mode"] = bool(armed)
        midi["enabled"] = True if armed or midi.get("binding") else midi.get("enabled", False)
        self._midi_learn_armed = bool(armed)
        return {"ok": True, **self.status()}

    def arm_dmx_learn(self, armed: bool = True) -> dict:
        if not self.config.live_conversation_enabled:
            return {"ok": False, "error": "Enable Live Conversation first.", **self.status()}
        dmx = self.config.activation.setdefault("dmx", copy.deepcopy(DEFAULT_CONFIG["activation"]["dmx"]))
        dmx["learn_mode"] = bool(armed)
        dmx["enabled"] = True if armed or dmx.get("binding") else dmx.get("enabled", False)
        self._dmx_learn_armed = bool(armed)
        return {"ok": True, **self.status()}

    def ingest_midi_message(self, msg: dict) -> dict:
        """Process an incoming MIDI message for learn or trigger."""
        midi = self.config.activation.get("midi") or {}
        if midi.get("learn_mode") or self._midi_learn_armed:
            binding = MidiBinding(
                type=msg.get("type", "note"),
                channel=int(msg.get("channel", 1)),
                note_or_cc=int(msg.get("note_or_cc", msg.get("note", msg.get("control", 0)))),
                value_min=max(1, int(msg.get("value", 127)) // 2),
                value_max=127,
                port_name=msg.get("port_name", ""),
            )
            self.config.set_midi_binding(binding)
            self._midi_learn_armed = False
            return {
                "ok": True,
                "learned": True,
                "binding": binding.to_dict(),
                **self.status(),
            }

        if not self.config.live_conversation_enabled or not midi.get("enabled"):
            return {"ok": False, "triggered": False, **self.status()}

        binding = self.config.get_midi_binding()
        if binding and binding.matches(msg):
            self._listening = True
            return {"ok": True, "triggered": True, **self.status()}
        return {"ok": True, "triggered": False, **self.status()}

    def ingest_dmx_frame(self, frame: dict) -> dict:
        """Process a DMX frame for learn or trigger."""
        dmx = self.config.activation.get("dmx") or {}
        universe = int(frame.get("universe", 1))
        channels = frame.get("channels") or {}

        if dmx.get("learn_mode") or self._dmx_learn_armed:
            # Learn the channel with the largest rising delta
            best_ch, best_val, best_delta = None, 0, 0
            for ch, raw in channels.items():
                ch_i = int(ch)
                val = int(raw)
                prev = self._last_dmx_values.get((universe, ch_i), 0)
                delta = val - prev
                if delta > best_delta:
                    best_delta, best_ch, best_val = delta, ch_i, val
                self._last_dmx_values[(universe, ch_i)] = val
            if best_ch is None:
                return {"ok": False, "error": "No DMX channel change detected.", **self.status()}
            binding = DmxBinding(
                universe=universe,
                channel=best_ch,
                threshold=max(1, best_val // 2 if best_val else 128),
                rising_edge=True,
            )
            self.config.set_dmx_binding(binding)
            self._dmx_learn_armed = False
            return {
                "ok": True,
                "learned": True,
                "binding": binding.to_dict(),
                **self.status(),
            }

        if not self.config.live_conversation_enabled or not dmx.get("enabled"):
            # Still track values for future learn
            for ch, raw in channels.items():
                self._last_dmx_values[(universe, int(ch))] = int(raw)
            return {"ok": False, "triggered": False, **self.status()}

        binding = self.config.get_dmx_binding()
        if not binding:
            return {"ok": True, "triggered": False, **self.status()}

        key = (binding.universe, binding.channel)
        prev = self._last_dmx_values.get(key, 0)
        for ch, raw in channels.items():
            self._last_dmx_values[(universe, int(ch))] = int(raw)
        if binding.matches(frame, previous_value=prev):
            self._listening = True
            return {"ok": True, "triggered": True, **self.status()}
        return {"ok": True, "triggered": False, **self.status()}

    def release_listening(self) -> dict:
        self._listening = False
        self._ptt_active = False
        return {"ok": True, **self.status()}


class DashboardController:
    """Controller for voice/audio interaction from OS dashboard."""

    def __init__(self, config_path: Optional[Path] = None):
        if config_path is None:
            config_path = Path("Cursor Docs/config/voice-audio-config.json")
        self.config_path = config_path
        self.config = VoiceAudioConfig.load(config_path)
        self.activation = ConversationActivationController(self.config)
        self._voice_manager = None
        self._audio_engine = None
        self._performance_analyzer = None

    def toggle_live_conversation(self, enabled: bool) -> dict:
        """Master switch — OFF by default. Disabling stops all listening."""
        self.config.live_conversation_enabled = bool(enabled)
        self.config.voice_enabled = bool(enabled) and self.config.is_listening_allowed()
        if not enabled:
            self.activation.release_listening()
            act = self.config.activation
            for key in ("midi", "dmx"):
                if key in act:
                    act[key]["learn_mode"] = False
            if self._voice_manager:
                self._voice_manager.disable()
        self.config.save(self.config_path)
        return self.activation.status()

    def toggle_voice(self, enabled: bool):
        """Legacy alias — maps to live conversation master."""
        return self.toggle_live_conversation(enabled)

    def toggle_audio_capture(self, enabled: bool):
        self.config.audio_capture_enabled = enabled
        self.config.save(self.config_path)

    def set_audio_source(self, source: str):
        if source not in ["microphone", "output", "both"]:
            raise ValueError(f"Invalid audio source: {source}")
        self.config.audio_source = source
        self.config.save(self.config_path)

    def get_available_devices(self) -> dict:
        self._ensure_audio_engine()
        return self._audio_engine.get_device_info("both")

    def get_config(self) -> dict:
        cfg = self.config.to_dict()
        cfg["activation_status"] = self.activation.status()
        cfg["external_device_types"] = EXTERNAL_DEVICE_TYPES
        cfg["activation_mode_order"] = ACTIVATION_MODE_ORDER
        return cfg

    def update_config(self, updates: dict) -> dict:
        """Update configuration from dashboard Settings."""
        if not updates:
            return self.get_config()

        # Nested activation merge
        if "activation" in updates and isinstance(updates["activation"], dict):
            self.config.activation = _deep_merge(self.config.activation, updates["activation"])
            wake = self.config.activation.get("wake_name") or {}
            self.config.use_wake_word = bool(wake.get("enabled"))
            self.config.wake_word = wake.get("name") or self.config.wake_word
            del updates["activation"]

        for key, value in updates.items():
            if hasattr(self.config, key) and key != "activation":
                setattr(self.config, key, value)

        # Enforce: if master off, voice off and no continuous listening
        if not self.config.live_conversation_enabled:
            self.config.voice_enabled = False
            self.config.continuous_listening = False
            self.activation.release_listening()
        else:
            wake = self.config.activation.get("wake_name") or {}
            self.config.continuous_listening = bool(wake.get("enabled"))
            self.config.voice_enabled = self.config.is_listening_allowed()

        self.config.save(self.config_path)
        self.activation.config = self.config
        return self.get_config()

    def start_performance_session(self, performance_type: str = "playing") -> dict:
        self._ensure_performance_analyzer()
        enable_voice = (
            self.config.live_conversation_enabled
            and self.config.is_listening_allowed()
        )
        session = self._performance_analyzer.start_session(
            performance_type=performance_type,
            audio_source=self.config.audio_source,
            enable_voice=enable_voice,
            save_audio=self.config.save_recordings,
        )
        return {
            "session_id": session.session_id,
            "started_at": session.started_at,
            "performance_type": session.performance_type,
            "voice_enabled": enable_voice,
            "audio_source": self.config.audio_source,
        }

    def end_performance_session(self) -> Optional[dict]:
        if not self._performance_analyzer:
            return None
        session = self._performance_analyzer.end_session()
        if session:
            return {
                "session_id": session.session_id,
                "started_at": session.started_at,
                "ended_at": session.ended_at,
                "feedback_count": len(session.feedback),
                "conversation_messages": len(session.conversation),
            }
        return None

    def _ensure_voice_manager(self):
        if self._voice_manager is None:
            from voice_interaction import VoiceInteractionManager
            try:
                import sys
                sys.path.insert(0, str(Path(__file__).parent.parent / "artist-context"))
                from artist_context import ArtistContextManager
                context_file = Path("Cursor Docs/context/artist-context.json")
                if context_file.exists() and self.config.personalized_feedback:
                    context_manager = ArtistContextManager(context_file)
                    self._voice_manager = VoiceInteractionManager(
                        artist_context_manager=context_manager,
                        stt_engine=self.config.stt_engine,
                        tts_engine=self.config.tts_engine,
                    )
                else:
                    self._voice_manager = VoiceInteractionManager(
                        stt_engine=self.config.stt_engine,
                        tts_engine=self.config.tts_engine,
                    )
            except ImportError:
                self._voice_manager = VoiceInteractionManager(
                    stt_engine=self.config.stt_engine,
                    tts_engine=self.config.tts_engine,
                )

    def _ensure_audio_engine(self):
        if self._audio_engine is None:
            from audio_capture import AudioCaptureEngine
            self._audio_engine = AudioCaptureEngine()

    def _ensure_performance_analyzer(self):
        if self._performance_analyzer is None:
            from performance_analyzer import PerformanceAnalyzer
            try:
                import sys
                sys.path.insert(0, str(Path(__file__).parent.parent / "artist-context"))
                from artist_context import ArtistContextManager
                context_file = Path("Cursor Docs/context/artist-context.json")
                if context_file.exists() and self.config.personalized_feedback:
                    context_manager = ArtistContextManager(context_file)
                    self._performance_analyzer = PerformanceAnalyzer(
                        artist_context_manager=context_manager
                    )
                else:
                    self._performance_analyzer = PerformanceAnalyzer()
            except ImportError:
                self._performance_analyzer = PerformanceAnalyzer()


def create_default_config(path: Optional[Path] = None) -> VoiceAudioConfig:
    """Create default configuration file (live conversation OFF)."""
    config = VoiceAudioConfig.from_dict({})
    config_path = path or Path("Cursor Docs/config/voice-audio-config.json")
    config.save(config_path)
    return config


if __name__ == "__main__":
    cfg = create_default_config()
    print(f"Created default configuration")
    print(f"  Live conversation: {cfg.live_conversation_enabled} (disabled by default)")
    print(f"  Enabled modes: {cfg.enabled_activation_modes()}")
    print(f"  Push-to-talk available when enabled: {(cfg.activation.get('push_to_talk') or {}).get('enabled')}")
