"""Performance analyzer for real-time feedback during playing/singing.

Integrates:
- Audio capture (microphone/output)
- Real-time audio analysis
- Voice interaction
- Artist context for personalized feedback
"""
from __future__ import annotations

from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional
import threading
import time

from audio_capture import AudioCaptureEngine, RealTimeAnalyzer, AudioCapture
from voice_interaction import VoiceInteractionManager, VoiceMessage


@dataclass
class PerformanceSession:
    """Performance analysis session.
    
    Attributes:
        session_id: Unique session identifier
        started_at: Session start time
        performance_type: Type (singing, playing, mixing, etc.)
        audio_captures: Captured audio segments
        analysis_results: Real-time analysis results
        conversation: Voice conversation during session
        feedback: AI feedback and suggestions
        ended_at: Session end time
    """
    session_id: str
    started_at: str
    performance_type: str
    audio_captures: list[AudioCapture] = field(default_factory=list)
    analysis_results: list[dict] = field(default_factory=list)
    conversation: list[VoiceMessage] = field(default_factory=list)
    feedback: list[str] = field(default_factory=list)
    ended_at: Optional[str] = None
    
    def add_feedback(self, feedback: str):
        """Add performance feedback."""
        self.feedback.append({
            'timestamp': datetime.now().isoformat(),
            'feedback': feedback
        })
    
    def save(self, filepath: Path):
        """Save session to file."""
        import json
        
        data = {
            'session_id': self.session_id,
            'started_at': self.started_at,
            'ended_at': self.ended_at,
            'performance_type': self.performance_type,
            'audio_captures': len(self.audio_captures),
            'analysis_results': self.analysis_results,
            'conversation': [
                {
                    'text': m.text,
                    'speaker': m.speaker,
                    'timestamp': m.timestamp
                }
                for m in self.conversation
            ],
            'feedback': self.feedback
        }
        
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)


class PerformanceAnalyzer:
    """Analyze performances with real-time feedback."""
    
    def __init__(self, artist_context_manager=None):
        """Initialize performance analyzer.
        
        Args:
            artist_context_manager: Optional artist context for personalized feedback
        """
        self.artist_context = artist_context_manager
        self.audio_engine = AudioCaptureEngine()
        self.analyzer = RealTimeAnalyzer()
        self.voice_manager = VoiceInteractionManager(
            artist_context_manager=artist_context_manager
        )
        
        self.current_session: Optional[PerformanceSession] = None
        self.is_analyzing = False
    
    def start_session(
        self,
        performance_type: str = 'playing',
        audio_source: str = 'microphone',
        enable_voice: bool = True,
        save_audio: bool = True
    ) -> PerformanceSession:
        """Start performance analysis session.
        
        Args:
            performance_type: Type of performance (singing, playing, mixing, etc.)
            audio_source: Audio source (microphone, output, both)
            enable_voice: Enable voice interaction
            save_audio: Save audio recordings
            
        Returns:
            New performance session
        """
        session = PerformanceSession(
            session_id=f"performance_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            started_at=datetime.now().isoformat(),
            performance_type=performance_type
        )
        
        self.current_session = session
        self.is_analyzing = True
        
        # Enable voice interaction if requested
        if enable_voice:
            self.voice_manager.enable()
            
            # Welcome message
            if self.artist_context:
                profile = self.artist_context.context.get_profile_summary()
                welcome = f"Ready to analyze your {performance_type}. I'll listen and provide feedback based on your {', '.join(profile['top_genres'][:2])} style."
            else:
                welcome = f"Ready to analyze your {performance_type}. Start whenever you're ready!"
            
            self.voice_manager.tts.speak(welcome)
        
        # Start audio capture with real-time analysis callback
        save_path = Path(f"recordings/{session.session_id}.wav") if save_audio else None
        
        self.audio_engine.start_capture(
            source=audio_source,
            callback=self._analysis_callback,
            save_to=save_path
        )
        
        print(f"\n=== Performance Session Started ===")
        print(f"Type: {performance_type}")
        print(f"Audio: {audio_source}")
        print(f"Voice: {'Enabled' if enable_voice else 'Disabled'}")
        print("=" * 40 + "\n")
        
        return session
    
    def end_session(self) -> Optional[PerformanceSession]:
        """End performance analysis session.
        
        Returns:
            Ended session with summary
        """
        if not self.current_session:
            return None
        
        self.is_analyzing = False
        
        # Stop audio capture
        audio_capture = self.audio_engine.stop_capture()
        if audio_capture:
            self.current_session.audio_captures.append(audio_capture)
        
        # Get analysis summary
        summary = self.analyzer.get_session_summary()
        self.current_session.analysis_results.append(summary)
        
        # Generate final feedback
        feedback = self._generate_session_feedback(summary)
        self.current_session.add_feedback(feedback)
        
        # Speak feedback
        if self.voice_manager.is_enabled:
            self.voice_manager.tts.speak(feedback)
        
        # Mark session as ended
        self.current_session.ended_at = datetime.now().isoformat()
        
        # Save session
        save_path = Path("Cursor Docs/performances") / f"{self.current_session.session_id}.json"
        self.current_session.save(save_path)
        
        # Disable voice
        if self.voice_manager.is_enabled:
            self.voice_manager.disable()
        
        print(f"\n=== Performance Session Ended ===")
        print(f"Duration: {summary.get('duration_seconds', 0):.1f} seconds")
        print(f"Feedback: {feedback}")
        print("=" * 40 + "\n")
        
        session = self.current_session
        self.current_session = None
        
        return session
    
    def _analysis_callback(self, audio_chunk, frames, time_info):
        """Callback for real-time audio analysis."""
        if not self.is_analyzing or not self.current_session:
            return
        
        # Analyze chunk
        results = self.analyzer.analyze_chunk(audio_chunk, 44100)
        
        # Store results
        self.current_session.analysis_results.append(results)
        
        # Provide real-time feedback if needed
        if results['is_clipping']:
            feedback = "Watch your levels - detecting clipping"
            self.current_session.add_feedback(feedback)
            
            if self.voice_manager.is_enabled:
                # Queue feedback (don't interrupt current speech)
                print(f"[FEEDBACK] {feedback}")
    
    def _generate_session_feedback(self, summary: dict) -> str:
        """Generate feedback based on session summary.
        
        Args:
            summary: Session summary from analyzer
            
        Returns:
            Feedback text
        """
        feedback_parts = []
        
        # Duration
        duration = summary.get('duration_seconds', 0)
        feedback_parts.append(f"Great session - {duration:.1f} seconds of performance.")
        
        # Clipping warnings
        if summary.get('clipping_detected'):
            feedback_parts.append(f"Detected clipping in {summary['clipping_count']} segments. Consider reducing your input gain.")
        else:
            feedback_parts.append("Good level control - no clipping detected.")
        
        # Pitch analysis
        if 'avg_pitch' in summary:
            avg_pitch = summary['avg_pitch']
            
            # Provide musical context
            if 80 < avg_pitch < 100:
                note_context = "in the low E to G range"
            elif 200 < avg_pitch < 300:
                note_context = "around middle C"
            elif 400 < avg_pitch < 500:
                note_context = "in the tenor range"
            else:
                note_context = f"around {avg_pitch:.0f} Hz"
            
            feedback_parts.append(f"Average pitch was {note_context}.")
        
        # Personalized feedback based on artist context
        if self.artist_context:
            profile = self.artist_context.context.get_profile_summary()
            
            if profile['favorite_techniques']:
                technique = profile['favorite_techniques'][0]
                feedback_parts.append(f"This would pair well with your {technique} approach.")
        
        return " ".join(feedback_parts)
    
    def ask_question(self, timeout: float = 10.0) -> Optional[str]:
        """Listen for and respond to user question during session.
        
        Args:
            timeout: Max time to wait for speech
            
        Returns:
            Response text
        """
        if not self.voice_manager.is_enabled:
            return None
        
        response = self.voice_manager.listen_and_respond(timeout=timeout)
        
        if response and self.current_session:
            self.current_session.conversation.append(response)
        
        return response.text if response else None
    
    def provide_feedback(self, feedback: str):
        """Provide verbal feedback during session.
        
        Args:
            feedback: Feedback text
        """
        if self.current_session:
            self.current_session.add_feedback(feedback)
        
        if self.voice_manager.is_enabled:
            self.voice_manager.tts.speak(feedback)


def demo_performance_session():
    """Demo performance analysis session."""
    print("=== Performance Analyzer Demo ===\n")
    
    # Create analyzer (with optional artist context)
    try:
        from pathlib import Path
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent / 'artist-context'))
        
        from artist_context import ArtistContextManager
        
        context_file = Path("Cursor Docs/context/artist-context.json")
        if context_file.exists():
            context_manager = ArtistContextManager(context_file)
            analyzer = PerformanceAnalyzer(artist_context_manager=context_manager)
            print("Loaded artist context for personalized feedback")
        else:
            analyzer = PerformanceAnalyzer()
            print("No artist context found - using generic feedback")
    
    except ImportError:
        analyzer = PerformanceAnalyzer()
        print("Artist context not available - using generic feedback")
    
    # Start session
    session = analyzer.start_session(
        performance_type='playing',
        audio_source='microphone',
        enable_voice=True,
        save_audio=True
    )
    
    # Simulate performance (in real use, this would be actual playing)
    print("Simulating 10 second performance...")
    time.sleep(10)
    
    # Optional: Ask question mid-performance
    # print("\nYou can ask a question now:")
    # analyzer.ask_question(timeout=5.0)
    
    # End session
    ended_session = analyzer.end_session()
    
    print(f"\nSession saved to: Cursor Docs/performances/{ended_session.session_id}.json")


if __name__ == "__main__":
    demo_performance_session()
