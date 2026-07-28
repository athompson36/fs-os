# Voice & Audio Interaction Context

## Overview

The Voice & Audio Interaction System enables real-time conversation with Flyover Studio OS and live performance analysis. It captures audio from microphone and computer output, provides intelligent feedback using AI, and allows natural voice-based control of the studio environment.

## Core Capabilities

### 1. Voice Interaction
- **Natural Conversation**: Back-and-forth dialogue with the AI assistant
- **Speech-to-Text**: Multiple engine support (Google, Sphinx, Whisper)
- **Text-to-Speech**: AI responses with natural voices
- **Context-Aware**: Leverages artist context for personalized responses
- **Wake Word**: Optional "Hey Studio" activation for hands-free operation
- **Continuous Mode**: Always-listening for seamless interaction

### 2. Audio Capture
- **Microphone Input**: Singing, playing instruments, voice commands
- **Computer Output**: DAW playback, virtual instruments, system audio
- **Simultaneous Capture**: Both sources for comprehensive monitoring
- **High-Quality Recording**: Professional sample rates (44.1kHz/48kHz)
- **Loopback Support**: Automatic system audio routing detection

### 3. Real-Time Analysis
- **Level Monitoring**: RMS and peak detection
- **Pitch Detection**: Fundamental frequency estimation
- **Clipping Detection**: Automatic overload warnings
- **Silence Detection**: Pause and gap identification
- **Performance Metrics**: Comprehensive session statistics

### 4. Performance Analysis
- **Session Recording**: Complete performance capture
- **Intelligent Feedback**: AI-powered suggestions and coaching
- **Real-Time Guidance**: Mid-performance assistance
- **Session Summaries**: Detailed post-performance analysis
- **Interactive Questions**: Ask for help during performance

## Integration Points

### Artist Context System
The voice/audio system deeply integrates with the Artist Context System:

1. **Personalized Feedback**
   - Suggestions based on preferred genres
   - Technique recommendations aligned with style
   - Goal-oriented coaching and progress tracking

2. **Context-Aware Responses**
   ```python
   # AI loads artist context on startup
   from artist_context import ArtistContextManager
   from performance_analyzer import PerformanceAnalyzer
   
   context = ArtistContextManager(Path("Cursor Docs/context/artist-context.json"))
   analyzer = PerformanceAnalyzer(artist_context_manager=context)
   
   # Feedback is now personalized
   session = analyzer.start_session('playing', enable_voice=True)
   # AI: "Ready to analyze your Progressive House production."
   ```

3. **Continuous Learning**
   - Performance sessions contribute to artist profile
   - Expressed preferences during conversation are captured
   - Technique usage is tracked and weighted

### Music Intelligence Subsystem
Potential integration points (future):

1. **Library Analysis**
   - Compare performance to catalog tracks
   - Suggest similar tracks from library
   - Reference BPM/key from analyzed tracks

2. **Controller Mapping**
   - Voice commands to trigger controller functions
   - "Map this knob to filter cutoff"
   - Hands-free mapping workflow

3. **Duplicate Detection**
   - Voice-guided duplicate review
   - "Play next duplicate"
   - "Keep this version, quarantine the other"

### OS Dashboard
The system is controlled via the OS dashboard:

1. **Configuration**
   ```json
   {
     "voice_enabled": true,
     "audio_capture_enabled": true,
     "audio_source": "microphone",
     "use_wake_word": false,
     "personalized_feedback": true,
     "save_recordings": true
   }
   ```

2. **Dashboard Controls**
   - Toggle voice interaction on/off
   - Select audio source (mic/output/both)
   - Start/stop performance sessions
   - View session history
   - Configure preferences

3. **Real-Time Indicators**
   - Voice status (listening/speaking)
   - Audio level meters
   - Analysis activity
   - Session duration

## Usage Patterns

### Pattern 1: Quick Question
```
User: "Hey Studio" (or clicks voice button)
AI: "How can I help?"
User: "What BPM should I use for deep house?"
AI: "Deep house typically ranges from 120-125 BPM. Based on your library, you favor 122 BPM."
```

### Pattern 2: Performance Analysis
```
User: Clicks "Start Performance Session"
AI: "Ready to analyze your playing. Start whenever you're ready."
[User plays instrument]
AI: [Real-time level monitoring, pitch detection]
User: "How's my timing?"
AI: "Your timing is solid. Consider accentuating the downbeats more."
[User continues]
User: Clicks "End Session"
AI: "Great 5-minute session. Good dynamics, no clipping. Average pitch was 220 Hz (A3). This would work well with your ambient style."
```

### Pattern 3: Mix Analysis
```
User: Selects audio source: "Computer Output"
User: Starts performance session: "Mixing"
AI: "Ready to analyze your mix."
[User plays mix in DAW]
AI: [Monitors levels, detects clipping]
AI: "Watch your levels - detecting clipping on the high end."
User: "How's the bass?"
AI: "Bass is well-balanced, sitting nicely at -12 dB RMS."
```

### Pattern 4: Songwriting Session
```
User: Starts session: "Songwriting"
[User plays melody ideas]
User: "Does this melody work?"
AI: [Analyzes pitch contour] "The melody has good movement. Consider resolving to the tonic for a stronger ending."
User: "Suggest a chord progression."
AI: "Based on your Progressive House style, try: Cmin - Ab - Eb - Bb. This creates tension and release."
[User plays chords]
User: "Perfect! Let me try a variation."
AI: "Excellent! The progression flows naturally. Record this when you're ready."
```

## Technical Architecture

### Component Flow
```
[Microphone/Output] 
    ↓
[Audio Capture Engine]
    ↓
[Real-Time Analyzer] → [Performance Feedback]
    ↓
[Voice Interaction Manager] ← [Artist Context]
    ↓
[AI Response] → [Text-to-Speech]
```

### Data Flow
```
Audio Input → Capture → Analysis → Context Integration → Response Generation → TTS Output
                ↓            ↓              ↓
             Recording   Metrics      Artist Profile
```

### Session Data
```
Performance Session
├── Audio Recording (WAV)
├── Analysis Results (JSON)
│   ├── RMS levels
│   ├── Peak levels
│   ├── Pitch data
│   ├── Clipping events
│   └── Session statistics
├── Conversation (JSON)
│   ├── User utterances
│   ├── AI responses
│   ├── Timestamps
│   └── Confidence scores
└── Feedback (JSON)
    ├── Real-time warnings
    ├── Mid-session suggestions
    └── Final summary
```

## Configuration

### Default Settings
- **Voice**: Disabled by default
- **Audio Capture**: Disabled by default
- **Audio Source**: Microphone
- **STT Engine**: Google (requires internet)
- **TTS Engine**: pyttsx3 (offline, native OS)
- **Wake Word**: Disabled
- **Save Recordings**: Enabled
- **Personalized Feedback**: Enabled (if artist context exists)

### Recommended Setup
1. **For Performance Analysis**: 
   - Source: Microphone
   - Voice: Enabled
   - Save Recordings: Enabled

2. **For Mix Analysis**:
   - Source: Computer Output
   - Voice: Enabled
   - Save Recordings: Optional

3. **For Quick Questions**:
   - Voice: Enabled
   - Wake Word: Optional
   - Audio Capture: Disabled

4. **For Privacy**:
   - Use Sphinx STT (offline)
   - Use pyttsx3 TTS (offline)
   - Disable save recordings

## System Requirements

### Minimum
- Python 3.8+
- 4 GB RAM
- Microphone or audio interface
- Internet (for Google STT/TTS)

### Recommended
- Python 3.10+
- 8 GB RAM
- Audio interface with low latency
- Offline STT/TTS engines installed

### Audio Device Setup
- **Windows**: Enable "Stereo Mix" for output capture
- **macOS**: Install BlackHole for output capture
- **Linux**: Configure PulseAudio monitor

## Privacy & Data Handling

### Local Processing
- All audio analysis runs locally
- No cloud upload of recordings
- Sessions stored in local filesystem

### Cloud Services (Optional)
- **Google STT**: Sends audio to Google for transcription (requires internet)
- **Google TTS**: Sends text to Google for synthesis (requires internet)
- **Alternative**: Use offline engines (Sphinx, Whisper, pyttsx3)

### Data Retention
- **Recordings**: Stored in `recordings/` (if enabled)
- **Conversations**: Stored in `Cursor Docs/conversations/`
- **Sessions**: Stored in `Cursor Docs/performances/`
- **User Control**: All retention is configurable

### Security
- No telemetry or analytics
- No external API keys stored (except user-provided)
- All data remains on local machine
- Optional: Encryption at rest for sensitive recordings

## Performance Considerations

### Latency
- Audio capture: ~50ms (2048 sample buffer at 44.1kHz)
- STT latency: 
  - Google: 500-1000ms (network dependent)
  - Sphinx: <100ms (local)
  - Whisper: 200-500ms (local, model dependent)
- TTS latency:
  - pyttsx3: <100ms (local)
  - gTTS: 500-1000ms (network dependent)

### Resource Usage
- CPU: 5-15% (audio capture + analysis)
- RAM: 200-500 MB
- Disk: 10 MB/minute (WAV recording, stereo 44.1kHz)

### Optimization
- Use smaller buffer sizes for lower latency (if audio interface supports)
- Use local STT/TTS engines for offline operation
- Disable recording if not needed
- Use mono capture if stereo not required

## Troubleshooting

### Common Issues

1. **No microphone detected**
   - Check system permissions
   - Run `test_audio_devices()` to list available devices
   - Verify microphone is connected and enabled

2. **Output capture not working**
   - Enable loopback device (Stereo Mix, BlackHole, etc.)
   - Check OS audio routing settings

3. **STT not recognizing speech**
   - Check internet connection (Google STT)
   - Adjust ambient noise calibration
   - Speak clearly and at normal volume
   - Try different STT engine

4. **TTS not speaking**
   - Check system audio output
   - Verify TTS engine is installed
   - Try different TTS engine

5. **High latency**
   - Use local STT/TTS engines
   - Reduce buffer size
   - Close other audio applications

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test components individually
from audio_capture import test_audio_devices
test_audio_devices()

from voice_interaction import test_voice_interaction
test_voice_interaction()
```

## Future Enhancements

### Near-Term
- Multi-language support (Spanish, French, German, etc.)
- Custom wake word training
- Advanced pitch correction suggestions
- Harmonic analysis and chord detection
- Rhythm and timing analysis
- Vocal range detection

### Long-Term
- DAW integration (control DAW via voice)
- MIDI output for detected pitches
- Real-time transcription overlay
- Mobile companion app
- Cloud sync for session history (optional)
- AI-powered practice routines
- Collaborative session analysis

### Advanced Analysis
- Formant analysis for vocal coaching
- Articulation feedback
- Breath control analysis
- Vibrato measurement
- Emotion detection
- Performance anxiety indicators

## Related Documentation

- `tools/voice-audio-interaction/README.md` - System documentation
- `Cursor Docs/context/artist-context-integration.md` - Artist context integration
- `tools/artist-context/README.md` - Artist Context System
- `tools/music-intelligence/README.md` - Music Intelligence subsystem
- `Cursor Docs/workflows/` - Workflow documentation

## Quick Reference

### Enable/Disable Voice
```python
from dashboard_config import DashboardController
controller = DashboardController()
controller.toggle_voice(enabled=True)
```

### Start Performance Session
```python
from performance_analyzer import PerformanceAnalyzer
analyzer = PerformanceAnalyzer()
session = analyzer.start_session('playing', enable_voice=True)
# ... perform ...
summary = analyzer.end_session()
```

### List Available Devices
```python
from audio_capture import test_audio_devices
test_audio_devices()
```

### Configuration File
```
Cursor Docs/config/voice-audio-config.json
```

### Session Data
```
recordings/                      # Audio recordings (WAV)
Cursor Docs/conversations/       # Conversation transcripts (JSON)
Cursor Docs/performances/        # Performance sessions (JSON)
```
