"""Voice interaction system for natural conversation with the OS.

Enables:
- Speech-to-text (voice commands and conversation)
- Text-to-speech (AI responses)
- Natural back-and-forth conversation
- Context-aware responses using artist context
- Toggle on/off from OS dashboard
"""
from __future__ import annotations

import speech_recognition as sr
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, Callable
import threading
import queue
import time


@dataclass
class VoiceMessage:
    """Voice interaction message.
    
    Attributes:
        text: Transcribed/generated text
        speaker: 'user' or 'assistant'
        timestamp: When message was created
        audio_file: Optional audio file path
        confidence: Transcription confidence (if speech-to-text)
        metadata: Additional metadata
    """
    text: str
    speaker: str
    timestamp: str
    audio_file: Optional[Path] = None
    confidence: Optional[float] = None
    metadata: dict = field(default_factory=dict)


@dataclass
class ConversationSession:
    """Voice conversation session.
    
    Attributes:
        session_id: Unique session identifier
        started_at: Session start time
        messages: Conversation history
        is_active: Whether session is active
        context: Session context
    """
    session_id: str
    started_at: str
    messages: list[VoiceMessage] = field(default_factory=list)
    is_active: bool = True
    context: dict = field(default_factory=dict)
    
    def add_message(self, message: VoiceMessage):
        """Add message to conversation."""
        self.messages.append(message)
    
    def get_recent_context(self, num_messages: int = 10) -> list[VoiceMessage]:
        """Get recent conversation context."""
        return self.messages[-num_messages:]
    
    def save(self, filepath: Path):
        """Save conversation to file."""
        import json
        
        data = {
            'session_id': self.session_id,
            'started_at': self.started_at,
            'is_active': self.is_active,
            'context': self.context,
            'messages': [
                {
                    'text': m.text,
                    'speaker': m.speaker,
                    'timestamp': m.timestamp,
                    'audio_file': str(m.audio_file) if m.audio_file else None,
                    'confidence': m.confidence,
                    'metadata': m.metadata
                }
                for m in self.messages
            ]
        }
        
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)


class SpeechRecognitionEngine:
    """Speech-to-text engine using speech_recognition library."""
    
    def __init__(self, engine: str = 'google'):
        """Initialize speech recognition.
        
        Args:
            engine: Recognition engine ('google', 'sphinx', 'whisper')
        """
        self.recognizer = sr.Recognizer()
        self.engine = engine
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        with self.microphone as source:
            print("Calibrating for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Calibration complete")
    
    def listen(self, timeout: Optional[float] = None, phrase_time_limit: Optional[float] = None) -> Optional[sr.AudioData]:
        """Listen for speech input.
        
        Args:
            timeout: Max time to wait for speech
            phrase_time_limit: Max time for phrase
            
        Returns:
            AudioData or None
        """
        try:
            with self.microphone as source:
                print("Listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                return audio
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            print(f"Error listening: {e}")
            return None
    
    def transcribe(self, audio: sr.AudioData) -> tuple[Optional[str], Optional[float]]:
        """Transcribe audio to text.
        
        Args:
            audio: Audio data
            
        Returns:
            Tuple of (text, confidence)
        """
        try:
            if self.engine == 'google':
                text = self.recognizer.recognize_google(audio)
                # Google doesn't return confidence, estimate as 0.9
                return text, 0.9
            
            elif self.engine == 'sphinx':
                text = self.recognizer.recognize_sphinx(audio)
                return text, 0.7
            
            # For Whisper, would use whisper library directly
            # elif self.engine == 'whisper':
            #     import whisper
            #     ...
            
            return None, None
        
        except sr.UnknownValueError:
            return None, None
        except sr.RequestError as e:
            print(f"Recognition error: {e}")
            return None, None


class TextToSpeechEngine:
    """Text-to-speech engine for AI responses."""
    
    def __init__(self, engine: str = 'pyttsx3'):
        """Initialize TTS engine.
        
        Args:
            engine: TTS engine ('pyttsx3', 'gTTS', 'elevenlabs')
        """
        self.engine_name = engine
        
        if engine == 'pyttsx3':
            import pyttsx3
            self.engine = pyttsx3.init()
            
            # Configure voice properties
            voices = self.engine.getProperty('voices')
            # Try to find a pleasant voice
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
            
            self.engine.setProperty('rate', 175)  # Speed
            self.engine.setProperty('volume', 0.9)  # Volume
    
    def speak(self, text: str, save_to: Optional[Path] = None) -> bool:
        """Speak text aloud.
        
        Args:
            text: Text to speak
            save_to: Optional path to save audio
            
        Returns:
            True if successful
        """
        try:
            if self.engine_name == 'pyttsx3':
                if save_to:
                    self.engine.save_to_file(text, str(save_to))
                    self.engine.runAndWait()
                else:
                    self.engine.say(text)
                    self.engine.runAndWait()
                
                return True
            
            elif self.engine_name == 'gTTS':
                from gtts import gTTS
                tts = gTTS(text=text, lang='en')
                
                if save_to:
                    tts.save(str(save_to))
                else:
                    # Save to temp and play
                    import tempfile
                    import os
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as f:
                        tts.save(f.name)
                        
                        # Play audio
                        if os.system(f"afplay {f.name}") != 0:  # macOS
                            os.system(f"mpg123 {f.name}")  # Linux
                        
                        os.unlink(f.name)
                
                return True
        
        except Exception as e:
            print(f"TTS error: {e}")
            return False
        
        return False


class VoiceInteractionManager:
    """Manage voice interaction sessions with the OS."""
    
    def __init__(
        self,
        artist_context_manager=None,
        stt_engine: str = 'google',
        tts_engine: str = 'pyttsx3'
    ):
        """Initialize voice interaction manager.
        
        Args:
            artist_context_manager: Optional artist context for personalization
            stt_engine: Speech-to-text engine
            tts_engine: Text-to-speech engine
        """
        self.artist_context = artist_context_manager
        self.stt = SpeechRecognitionEngine(engine=stt_engine)
        self.tts = TextToSpeechEngine(engine=tts_engine)
        
        self.is_enabled = False
        self.current_session: Optional[ConversationSession] = None
        self.conversation_thread: Optional[threading.Thread] = None
        
        # Wake word for activation (optional)
        self.wake_word = "hey studio"
        self.use_wake_word = False
    
    def enable(self, use_wake_word: bool = False):
        """Enable voice interaction.
        
        Args:
            use_wake_word: Whether to use wake word activation
        """
        self.is_enabled = True
        self.use_wake_word = use_wake_word
        
        print("Voice interaction enabled")
        
        if use_wake_word:
            print(f"Say '{self.wake_word}' to activate")
            self.tts.speak(f"Voice interaction ready. Say {self.wake_word} to talk.")
        else:
            print("Continuous listening mode")
            self.tts.speak("Voice interaction ready. I'm listening.")
    
    def disable(self):
        """Disable voice interaction."""
        self.is_enabled = False
        
        if self.current_session:
            self.end_session()
        
        print("Voice interaction disabled")
        self.tts.speak("Voice interaction disabled")
    
    def start_session(self) -> ConversationSession:
        """Start a new conversation session.
        
        Returns:
            New conversation session
        """
        session = ConversationSession(
            session_id=f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            started_at=datetime.now().isoformat()
        )
        
        self.current_session = session
        
        # Load artist context if available
        if self.artist_context:
            session.context['artist_profile'] = self.artist_context.context.get_profile_summary()
        
        return session
    
    def end_session(self) -> Optional[ConversationSession]:
        """End current conversation session.
        
        Returns:
            Ended session
        """
        if self.current_session:
            self.current_session.is_active = False
            
            # Save session
            save_path = Path("Cursor Docs/conversations") / f"{self.current_session.session_id}.json"
            self.current_session.save(save_path)
            
            session = self.current_session
            self.current_session = None
            
            return session
        
        return None
    
    def listen_and_respond(self, timeout: float = 10.0) -> Optional[VoiceMessage]:
        """Listen for user speech and generate response.
        
        Args:
            timeout: Max time to wait for speech
            
        Returns:
            Assistant's response message
        """
        if not self.is_enabled:
            return None
        
        # Start session if needed
        if not self.current_session:
            self.start_session()
        
        # Listen for user input
        print("\n[Listening...]")
        audio = self.stt.listen(timeout=timeout)
        
        if audio is None:
            print("[No speech detected]")
            return None
        
        # Transcribe
        text, confidence = self.stt.transcribe(audio)
        
        if text is None:
            print("[Could not understand]")
            self.tts.speak("Sorry, I didn't catch that. Can you repeat?")
            return None
        
        print(f"\nYou: {text}")
        
        # Add user message to session
        user_message = VoiceMessage(
            text=text,
            speaker='user',
            timestamp=datetime.now().isoformat(),
            confidence=confidence
        )
        self.current_session.add_message(user_message)
        
        # Generate response
        response_text = self._generate_response(text)
        
        # Add assistant message
        assistant_message = VoiceMessage(
            text=response_text,
            speaker='assistant',
            timestamp=datetime.now().isoformat()
        )
        self.current_session.add_message(assistant_message)
        
        # Speak response
        print(f"\nAssistant: {response_text}")
        self.tts.speak(response_text)
        
        return assistant_message
    
    def _generate_response(self, user_text: str) -> str:
        """Generate response to user input.
        
        This is a placeholder - in production, this would call:
        - Cursor AI API
        - Artist context for personalization
        - Audio analysis results
        
        Args:
            user_text: User's transcribed speech
            
        Returns:
            Response text
        """
        user_lower = user_text.lower()
        
        # Handle common queries
        if any(word in user_lower for word in ['hello', 'hi', 'hey']):
            if self.artist_context:
                profile = self.artist_context.context.get_profile_summary()
                return f"Hi! Ready to help with your {', '.join(profile['top_genres'][:2])} production."
            return "Hi! How can I help with your music today?"
        
        elif 'what' in user_lower and 'working on' in user_lower:
            return "Let's work on your current project. What aspect would you like to focus on?"
        
        elif 'suggest' in user_lower or 'recommend' in user_lower:
            if self.artist_context:
                profile = self.artist_context.context.get_profile_summary()
                if profile['top_genres']:
                    return f"Based on your style, I suggest exploring {profile['top_genres'][0]} with focus on {profile['favorite_techniques'][0] if profile['favorite_techniques'] else 'new techniques'}."
            return "I can suggest production ideas. What are you in the mood to create?"
        
        elif 'help' in user_lower:
            return "I'm here to help! I can analyze your performance, suggest techniques, answer production questions, or just chat about music."
        
        elif 'analyze' in user_lower or 'performance' in user_lower:
            return "Ready to analyze your performance. Start playing and I'll listen!"
        
        else:
            # Generic response
            return "That's interesting. Tell me more about what you're thinking."
    
    def continuous_conversation(self, max_duration: Optional[float] = None):
        """Run continuous conversation loop.
        
        Args:
            max_duration: Optional max duration in seconds
        """
        start_time = time.time()
        
        print("\n=== Starting Continuous Conversation ===")
        print("Say anything to start talking, or 'stop listening' to end\n")
        
        while self.is_enabled:
            # Check duration limit
            if max_duration and (time.time() - start_time) > max_duration:
                print("\nSession time limit reached")
                break
            
            # Listen and respond
            response = self.listen_and_respond(timeout=10.0)
            
            # Check for stop command
            if self.current_session and self.current_session.messages:
                last_user = [m for m in self.current_session.messages if m.speaker == 'user']
                if last_user:
                    last_text = last_user[-1].text.lower()
                    if 'stop' in last_text and ('listening' in last_text or 'conversation' in last_text):
                        print("\nEnding conversation")
                        self.tts.speak("Conversation ended. Let me know if you need anything!")
                        break
        
        # End session
        self.end_session()
        print("\n=== Conversation Ended ===")


def test_voice_interaction():
    """Test voice interaction system."""
    print("=== Voice Interaction Test ===\n")
    
    # Create manager
    manager = VoiceInteractionManager()
    
    # Enable
    manager.enable(use_wake_word=False)
    
    # Single interaction test
    print("\nSingle interaction test:")
    manager.listen_and_respond(timeout=5.0)
    
    # Continuous conversation test (optional)
    # manager.continuous_conversation(max_duration=60)
    
    # Disable
    manager.disable()


if __name__ == "__main__":
    test_voice_interaction()
