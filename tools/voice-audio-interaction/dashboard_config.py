"""Dashboard configuration for voice and audio interaction.

Provides configuration options for the OS dashboard to control:
- Voice interaction toggle
- Audio source selection
- Performance analysis settings
- Conversation preferences
"""
from __future__ import annotations

from pathlib import Path
from dataclasses import dataclass, field
import json


@dataclass
class VoiceAudioConfig:
    """Configuration for voice and audio interaction.
    
    Attributes:
        voice_enabled: Enable voice interaction
        audio_capture_enabled: Enable audio capture
        audio_source: Audio source (microphone, output, both)
        stt_engine: Speech-to-text engine
        tts_engine: Text-to-speech engine
        use_wake_word: Use wake word activation
        wake_word: Wake word phrase
        continuous_listening: Enable continuous listening
        save_recordings: Save audio recordings
        save_conversations: Save conversation transcripts
        personalized_feedback: Use artist context for feedback
        real_time_analysis: Enable real-time analysis
        feedback_verbosity: Feedback level (minimal, normal, detailed)
        preferred_voice: Preferred TTS voice
        microphone_device: Microphone device index
        output_device: Output device index (for loopback)
    """
    voice_enabled: bool = False
    audio_capture_enabled: bool = False
    audio_source: str = 'microphone'
    stt_engine: str = 'google'
    tts_engine: str = 'pyttsx3'
    use_wake_word: bool = False
    wake_word: str = 'hey studio'
    continuous_listening: bool = False
    save_recordings: bool = True
    save_conversations: bool = True
    personalized_feedback: bool = True
    real_time_analysis: bool = True
    feedback_verbosity: str = 'normal'
    preferred_voice: Optional[str] = None
    microphone_device: Optional[int] = None
    output_device: Optional[int] = None
    
    @staticmethod
    def load(filepath: Path) -> VoiceAudioConfig:
        """Load configuration from file.
        
        Args:
            filepath: Path to config file
            
        Returns:
            VoiceAudioConfig instance
        """
        if not filepath.exists():
            return VoiceAudioConfig()
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        return VoiceAudioConfig(**data)
    
    def save(self, filepath: Path):
        """Save configuration to file.
        
        Args:
            filepath: Path to save config
        """
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'voice_enabled': self.voice_enabled,
            'audio_capture_enabled': self.audio_capture_enabled,
            'audio_source': self.audio_source,
            'stt_engine': self.stt_engine,
            'tts_engine': self.tts_engine,
            'use_wake_word': self.use_wake_word,
            'wake_word': self.wake_word,
            'continuous_listening': self.continuous_listening,
            'save_recordings': self.save_recordings,
            'save_conversations': self.save_conversations,
            'personalized_feedback': self.personalized_feedback,
            'real_time_analysis': self.real_time_analysis,
            'feedback_verbosity': self.feedback_verbosity,
            'preferred_voice': self.preferred_voice,
            'microphone_device': self.microphone_device,
            'output_device': self.output_device
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'voice_enabled': self.voice_enabled,
            'audio_capture_enabled': self.audio_capture_enabled,
            'audio_source': self.audio_source,
            'stt_engine': self.stt_engine,
            'tts_engine': self.tts_engine,
            'use_wake_word': self.use_wake_word,
            'wake_word': self.wake_word,
            'continuous_listening': self.continuous_listening,
            'save_recordings': self.save_recordings,
            'save_conversations': self.save_conversations,
            'personalized_feedback': self.personalized_feedback,
            'real_time_analysis': self.real_time_analysis,
            'feedback_verbosity': self.feedback_verbosity,
            'preferred_voice': self.preferred_voice,
            'microphone_device': self.microphone_device,
            'output_device': self.output_device
        }


class DashboardController:
    """Controller for voice/audio interaction from OS dashboard."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize dashboard controller.
        
        Args:
            config_path: Path to config file
        """
        if config_path is None:
            config_path = Path("Cursor Docs/config/voice-audio-config.json")
        
        self.config_path = config_path
        self.config = VoiceAudioConfig.load(config_path)
        
        # Initialize managers (lazy loaded)
        self._voice_manager = None
        self._audio_engine = None
        self._performance_analyzer = None
    
    def toggle_voice(self, enabled: bool):
        """Toggle voice interaction.
        
        Args:
            enabled: Enable or disable
        """
        self.config.voice_enabled = enabled
        self.config.save(self.config_path)
        
        if enabled:
            self._ensure_voice_manager()
            self._voice_manager.enable(use_wake_word=self.config.use_wake_word)
        else:
            if self._voice_manager:
                self._voice_manager.disable()
    
    def toggle_audio_capture(self, enabled: bool):
        """Toggle audio capture.
        
        Args:
            enabled: Enable or disable
        """
        self.config.audio_capture_enabled = enabled
        self.config.save(self.config_path)
    
    def set_audio_source(self, source: str):
        """Set audio source.
        
        Args:
            source: Audio source (microphone, output, both)
        """
        if source not in ['microphone', 'output', 'both']:
            raise ValueError(f"Invalid audio source: {source}")
        
        self.config.audio_source = source
        self.config.save(self.config_path)
    
    def start_performance_session(self, performance_type: str = 'playing') -> dict:
        """Start performance analysis session.
        
        Args:
            performance_type: Type of performance
            
        Returns:
            Session info
        """
        self._ensure_performance_analyzer()
        
        session = self._performance_analyzer.start_session(
            performance_type=performance_type,
            audio_source=self.config.audio_source,
            enable_voice=self.config.voice_enabled,
            save_audio=self.config.save_recordings
        )
        
        return {
            'session_id': session.session_id,
            'started_at': session.started_at,
            'performance_type': session.performance_type,
            'voice_enabled': self.config.voice_enabled,
            'audio_source': self.config.audio_source
        }
    
    def end_performance_session(self) -> Optional[dict]:
        """End current performance session.
        
        Returns:
            Session summary
        """
        if not self._performance_analyzer:
            return None
        
        session = self._performance_analyzer.end_session()
        
        if session:
            return {
                'session_id': session.session_id,
                'started_at': session.started_at,
                'ended_at': session.ended_at,
                'duration': session.ended_at,  # Would calculate actual duration
                'feedback_count': len(session.feedback),
                'conversation_messages': len(session.conversation)
            }
        
        return None
    
    def get_available_devices(self) -> dict:
        """Get available audio devices.
        
        Returns:
            Dict of available devices
        """
        self._ensure_audio_engine()
        return self._audio_engine.get_device_info('both')
    
    def get_config(self) -> dict:
        """Get current configuration.
        
        Returns:
            Configuration dict
        """
        return self.config.to_dict()
    
    def update_config(self, updates: dict):
        """Update configuration.
        
        Args:
            updates: Config updates
        """
        for key, value in updates.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        self.config.save(self.config_path)
    
    def _ensure_voice_manager(self):
        """Ensure voice manager is initialized."""
        if self._voice_manager is None:
            from voice_interaction import VoiceInteractionManager
            
            # Try to load artist context
            try:
                from pathlib import Path
                import sys
                sys.path.insert(0, str(Path(__file__).parent.parent / 'artist-context'))
                
                from artist_context import ArtistContextManager
                
                context_file = Path("Cursor Docs/context/artist-context.json")
                if context_file.exists() and self.config.personalized_feedback:
                    context_manager = ArtistContextManager(context_file)
                    self._voice_manager = VoiceInteractionManager(
                        artist_context_manager=context_manager,
                        stt_engine=self.config.stt_engine,
                        tts_engine=self.config.tts_engine
                    )
                else:
                    self._voice_manager = VoiceInteractionManager(
                        stt_engine=self.config.stt_engine,
                        tts_engine=self.config.tts_engine
                    )
            
            except ImportError:
                self._voice_manager = VoiceInteractionManager(
                    stt_engine=self.config.stt_engine,
                    tts_engine=self.config.tts_engine
                )
    
    def _ensure_audio_engine(self):
        """Ensure audio engine is initialized."""
        if self._audio_engine is None:
            from audio_capture import AudioCaptureEngine
            self._audio_engine = AudioCaptureEngine()
    
    def _ensure_performance_analyzer(self):
        """Ensure performance analyzer is initialized."""
        if self._performance_analyzer is None:
            from performance_analyzer import PerformanceAnalyzer
            
            # Try to load artist context
            try:
                from pathlib import Path
                import sys
                sys.path.insert(0, str(Path(__file__).parent.parent / 'artist-context'))
                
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


def create_default_config():
    """Create default configuration file."""
    config = VoiceAudioConfig()
    config_path = Path("Cursor Docs/config/voice-audio-config.json")
    config.save(config_path)
    
    print(f"Created default configuration at: {config_path}")
    print("\nDefault settings:")
    print(f"  Voice enabled: {config.voice_enabled}")
    print(f"  Audio capture enabled: {config.audio_capture_enabled}")
    print(f"  Audio source: {config.audio_source}")
    print(f"  STT engine: {config.stt_engine}")
    print(f"  TTS engine: {config.tts_engine}")
    print(f"  Use wake word: {config.use_wake_word}")
    print(f"  Save recordings: {config.save_recordings}")
    print(f"  Personalized feedback: {config.personalized_feedback}")


if __name__ == "__main__":
    create_default_config()
