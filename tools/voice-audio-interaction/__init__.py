"""Voice & Audio Interaction System for Flyover Studio OS.

Real-time voice interaction and performance analysis.

Live conversation is DISABLED by default. See dashboard Settings → Live Conversation.
"""
from dashboard_config import (
    VoiceAudioConfig,
    DashboardController,
    ConversationActivationController,
    MidiBinding,
    DmxBinding,
    create_default_config,
    DEFAULT_CONFIG,
    EXTERNAL_DEVICE_TYPES,
)

try:
    from audio_capture import (
        AudioStream,
        AudioCapture,
        AudioCaptureEngine,
        RealTimeAnalyzer,
        test_audio_devices,
    )
except ImportError:  # optional heavy deps (sounddevice, etc.)
    AudioStream = AudioCapture = AudioCaptureEngine = RealTimeAnalyzer = None
    def test_audio_devices(*a, **k):
        raise ImportError("sounddevice not installed")

try:
    from voice_interaction import (
        VoiceMessage,
        ConversationSession,
        SpeechRecognitionEngine,
        TextToSpeechEngine,
        VoiceInteractionManager,
        test_voice_interaction,
    )
except ImportError:
    VoiceMessage = ConversationSession = SpeechRecognitionEngine = None
    TextToSpeechEngine = VoiceInteractionManager = None
    def test_voice_interaction(*a, **k):
        raise ImportError("speech recognition deps not installed")

try:
    from performance_analyzer import (
        PerformanceSession,
        PerformanceAnalyzer,
        demo_performance_session,
    )
except ImportError:
    PerformanceSession = PerformanceAnalyzer = None
    def demo_performance_session(*a, **k):
        raise ImportError("performance analyzer deps not installed")

__version__ = "1.1.0"

__all__ = [
    "AudioStream",
    "AudioCapture",
    "AudioCaptureEngine",
    "RealTimeAnalyzer",
    "test_audio_devices",
    "VoiceMessage",
    "ConversationSession",
    "SpeechRecognitionEngine",
    "TextToSpeechEngine",
    "VoiceInteractionManager",
    "test_voice_interaction",
    "PerformanceSession",
    "PerformanceAnalyzer",
    "demo_performance_session",
    "VoiceAudioConfig",
    "DashboardController",
    "ConversationActivationController",
    "MidiBinding",
    "DmxBinding",
    "create_default_config",
    "DEFAULT_CONFIG",
    "EXTERNAL_DEVICE_TYPES",
]
