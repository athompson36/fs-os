"""Voice & Audio Interaction System for Flyover Studio OS.

Real-time voice interaction and performance analysis.

Main Components:
    - audio_capture: Audio capture from microphone and computer output
    - voice_interaction: Natural language voice conversation
    - performance_analyzer: Integrated performance analysis with feedback
    - dashboard_config: OS dashboard configuration and control

Quick Start:
    >>> from performance_analyzer import PerformanceAnalyzer
    >>> analyzer = PerformanceAnalyzer()
    >>> session = analyzer.start_session('playing', enable_voice=True)
    >>> # ... perform ...
    >>> summary = analyzer.end_session()

Dashboard Integration:
    >>> from dashboard_config import DashboardController
    >>> controller = DashboardController()
    >>> controller.toggle_voice(enabled=True)
    >>> controller.start_performance_session('playing')
"""
from audio_capture import (
    AudioStream,
    AudioCapture,
    AudioCaptureEngine,
    RealTimeAnalyzer,
    test_audio_devices
)

from voice_interaction import (
    VoiceMessage,
    ConversationSession,
    SpeechRecognitionEngine,
    TextToSpeechEngine,
    VoiceInteractionManager,
    test_voice_interaction
)

from performance_analyzer import (
    PerformanceSession,
    PerformanceAnalyzer,
    demo_performance_session
)

from dashboard_config import (
    VoiceAudioConfig,
    DashboardController,
    create_default_config
)

__version__ = "1.0.0"

__all__ = [
    # Audio Capture
    'AudioStream',
    'AudioCapture',
    'AudioCaptureEngine',
    'RealTimeAnalyzer',
    'test_audio_devices',
    
    # Voice Interaction
    'VoiceMessage',
    'ConversationSession',
    'SpeechRecognitionEngine',
    'TextToSpeechEngine',
    'VoiceInteractionManager',
    'test_voice_interaction',
    
    # Performance Analysis
    'PerformanceSession',
    'PerformanceAnalyzer',
    'demo_performance_session',
    
    # Dashboard Integration
    'VoiceAudioConfig',
    'DashboardController',
    'create_default_config',
]
