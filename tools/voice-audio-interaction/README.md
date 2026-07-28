# Voice & Audio Interaction System

Real-time voice interaction and performance analysis for Flyover Studio OS.

## Overview

The Voice & Audio Interaction System enables natural conversation with the OS and real-time analysis of musical performances. It captures audio from microphone and computer output, provides intelligent feedback, and allows hands-free operation through voice commands.

**Live conversation is OFF by default.** Enable it in Dashboard → Settings → Live Conversation, then choose activation modes (wake name, Push-to-Talk, keyboard shortcut, external device, MIDI Learn, DMX Learn). See `Cursor Docs/workflows/live-conversation-activation.md`.

## Key Features

### 🎤 Voice Interaction
- **Disabled by default**: Master switch must be turned on explicitly
- **Speech-to-Text**: Natural language input using Google Speech Recognition, Sphinx, or Whisper
- **Text-to-Speech**: AI responses with configurable voices
- **Natural Conversation via name**: User-selected wake name (not always-on)
- **Push-to-Talk**: Dashboard Hold-to-Talk button
- **Keyboard shortcut**: Configurable hotkey (capture in Settings)
- **External devices**: Footswitch, Stream Deck, gamepad, HID
- **MIDI Learn / DMX Learn**: Map hardware triggers to talk
- **Continuous Listening**: Only when Live Conversation + wake name are enabled

### 🎵 Audio Capture
- **Microphone Input**: Capture singing, playing instruments, or voice
- **Computer Audio Output**: Analyze DAW playback or virtual instrument output
- **Simultaneous Capture**: Monitor both sources for mixing analysis
- **High-Quality Recording**: 44.1kHz/48kHz sample rate support
- **Loopback Support**: Automatic detection of system audio routing

### 📊 Real-Time Analysis
- **Level Monitoring**: RMS and peak level detection
- **Pitch Detection**: Fundamental frequency estimation
- **Clipping Detection**: Automatic warning for overloads
- **Silence Detection**: Identify pauses and gaps
- **Performance Metrics**: Comprehensive session statistics

### 🎯 Performance Analysis
- **Session Recording**: Capture entire performance sessions
- **Intelligent Feedback**: Personalized suggestions based on artist context
- **Real-Time Coaching**: Mid-performance guidance and tips
- **Session Summaries**: Detailed post-performance analysis
- **Voice Interaction**: Ask questions during performance

### 🧠 Artist Context Integration
- **Personalized Feedback**: Suggestions tailored to your style and goals
- **Genre-Aware Analysis**: Feedback informed by your preferred genres
- **Technique Suggestions**: Based on your favorite production techniques
- **Progress Tracking**: Monitor improvement over time

## Components

### `audio_capture.py`
Audio capture engine for microphone and system audio.

**Classes:**
- `AudioStream`: Stream configuration
- `AudioCapture`: Captured audio data with save/load
- `AudioCaptureEngine`: Main capture engine with device management
- `RealTimeAnalyzer`: Real-time DSP analysis

**Features:**
- Multi-device support (microphone, loopback, simultaneous)
- Buffer management for low-latency analysis
- Automatic device enumeration
- Threaded capture for non-blocking operation

### `voice_interaction.py`
Natural language voice interaction system.

**Classes:**
- `VoiceMessage`: Individual conversation message
- `ConversationSession`: Conversation history and context
- `SpeechRecognitionEngine`: Speech-to-text with multiple engines
- `TextToSpeechEngine`: Text-to-speech with voice selection
- `VoiceInteractionManager`: Complete voice interaction system

**Features:**
- Multiple STT engines (Google, Sphinx, Whisper)
- Multiple TTS engines (pyttsx3, gTTS, ElevenLabs)
- Context-aware responses
- Conversation history
- Wake word support

### `performance_analyzer.py`
Integrated performance analysis with voice feedback.

**Classes:**
- `PerformanceSession`: Performance session data
- `PerformanceAnalyzer`: Complete analysis system

**Features:**
- Real-time performance monitoring
- Voice-guided feedback
- Session recording and archival
- Artist context integration
- Multi-modal analysis (audio + conversation)

### `dashboard_config.py`
OS dashboard configuration and control.

**Classes:**
- `VoiceAudioConfig`: Configuration data model
- `DashboardController`: Dashboard integration API

**Features:**
- Persistent configuration
- Runtime control (enable/disable features)
- Device selection
- Session management
- Configuration presets

## Usage

### Quick Start

```python
from performance_analyzer import PerformanceAnalyzer

# Create analyzer
analyzer = PerformanceAnalyzer()

# Start session with voice enabled
session = analyzer.start_session(
    performance_type='playing',
    audio_source='microphone',
    enable_voice=True,
    save_audio=True
)

# Perform (system is listening and analyzing)
# ...

# Ask question mid-performance
analyzer.ask_question()

# End session and get feedback
ended_session = analyzer.end_session()
```

### Voice-Only Interaction

```python
from voice_interaction import VoiceInteractionManager

# Create manager
manager = VoiceInteractionManager()

# Enable voice
manager.enable(use_wake_word=False)

# Single interaction
manager.listen_and_respond(timeout=10.0)

# Continuous conversation
manager.continuous_conversation(max_duration=300)

# Disable
manager.disable()
```

### Audio Capture Only

```python
from audio_capture import AudioCaptureEngine, RealTimeAnalyzer

# Create engine
engine = AudioCaptureEngine()
analyzer = RealTimeAnalyzer()

# Start capture with analysis
engine.start_capture(
    source='microphone',
    callback=lambda audio, frames, time: analyzer.analyze_chunk(audio, 44100)
)

# ... perform ...

# Stop and get results
capture = engine.stop_capture()
summary = analyzer.get_session_summary()

# Save recording
capture.save(Path("recordings/session.wav"))
```

### Dashboard Integration

```python
from dashboard_config import DashboardController

# Create controller
controller = DashboardController()

# Enable voice interaction
controller.toggle_voice(enabled=True)

# Set audio source
controller.set_audio_source('microphone')

# Start performance session
session_info = controller.start_performance_session('playing')

# ... perform ...

# End session
summary = controller.end_performance_session()
```

## Configuration

### Dashboard Settings

Configuration file: `Cursor Docs/config/voice-audio-config.json`

```json
{
  "voice_enabled": false,
  "audio_capture_enabled": false,
  "audio_source": "microphone",
  "stt_engine": "google",
  "tts_engine": "pyttsx3",
  "use_wake_word": false,
  "wake_word": "hey studio",
  "continuous_listening": false,
  "save_recordings": true,
  "save_conversations": true,
  "personalized_feedback": true,
  "real_time_analysis": true,
  "feedback_verbosity": "normal",
  "preferred_voice": null,
  "microphone_device": null,
  "output_device": null
}
```

### Audio Sources

- **`microphone`**: Capture microphone input (singing, playing, speaking)
- **`output`**: Capture computer audio output (DAW playback, virtual instruments)
- **`both`**: Capture both sources simultaneously (for mixing analysis)

### STT Engines

- **`google`**: Google Speech Recognition (requires internet, high accuracy)
- **`sphinx`**: CMU Sphinx (offline, lower accuracy)
- **`whisper`**: OpenAI Whisper (offline, high accuracy, requires model download)

### TTS Engines

- **`pyttsx3`**: Native OS TTS (offline, fast, good quality)
- **`gTTS`**: Google TTS (requires internet, natural voices)
- **`elevenlabs`**: ElevenLabs API (requires API key, premium voices)

### Feedback Verbosity

- **`minimal`**: Only critical warnings and summaries
- **`normal`**: Standard feedback and suggestions (default)
- **`detailed`**: Comprehensive analysis and coaching

## System Requirements

### Dependencies

```bash
pip install sounddevice soundfile numpy speech_recognition pyttsx3
```

**Optional:**
```bash
# For Whisper STT
pip install openai-whisper

# For Google TTS
pip install gtts

# For audio playback (Linux)
apt-get install mpg123

# For advanced analysis
pip install librosa
```

### Audio Device Setup

#### Windows
- **Microphone**: Automatic detection
- **Output Capture**: Enable "Stereo Mix" in Sound settings
  1. Right-click sound icon → Sounds
  2. Recording tab → Right-click → Show Disabled Devices
  3. Enable "Stereo Mix"

#### macOS
- **Microphone**: Automatic detection
- **Output Capture**: Requires virtual audio device
  - Install [BlackHole](https://github.com/ExistentialAudio/BlackHole)
  - Or use [Loopback](https://rogueamoeba.com/loopback/)

#### Linux
- **Microphone**: Automatic detection
- **Output Capture**: Use PulseAudio monitor
  ```bash
  pactl list sources | grep -i monitor
  ```

## Session Data

### Recordings
- **Location**: `recordings/`
- **Format**: WAV (44.1kHz, stereo)
- **Naming**: `performance_YYYYMMDD_HHMMSS.wav`

### Conversations
- **Location**: `Cursor Docs/conversations/`
- **Format**: JSON
- **Contents**: Transcripts with timestamps, confidence scores

### Performance Sessions
- **Location**: `Cursor Docs/performances/`
- **Format**: JSON
- **Contents**: Audio metadata, analysis results, feedback, conversation

## Integration with Artist Context

When artist context is available, the system provides:

1. **Personalized Greetings**
   - "Ready to analyze your Progressive House production"

2. **Genre-Aware Feedback**
   - Suggestions informed by your preferred genres
   - Technique recommendations aligned with your style

3. **Goal-Oriented Coaching**
   - Feedback related to your creative goals
   - Progress tracking toward aspirations

4. **Style-Specific Analysis**
   - Analysis weighted toward your preferences
   - Comparisons to your favorite tracks

## Example Workflows

### Workflow 1: Practice Session with Voice Coaching

```python
from performance_analyzer import PerformanceAnalyzer
from pathlib import Path
import sys
sys.path.append(str(Path('tools/artist-context')))
from artist_context import ArtistContextManager

# Load artist context
context = ArtistContextManager(Path("Cursor Docs/context/artist-context.json"))

# Create analyzer with context
analyzer = PerformanceAnalyzer(artist_context_manager=context)

# Start session
session = analyzer.start_session(
    performance_type='guitar practice',
    audio_source='microphone',
    enable_voice=True
)

# Practice for 20 minutes
# System provides real-time feedback
# Can ask questions: "How's my timing?" "What should I focus on?"

# End session
summary = analyzer.end_session()
# Receives personalized summary and suggestions
```

### Workflow 2: Mix Analysis

```python
from performance_analyzer import PerformanceAnalyzer

# Analyze DAW output
analyzer = PerformanceAnalyzer()

session = analyzer.start_session(
    performance_type='mixing',
    audio_source='output',  # Capture computer audio
    enable_voice=True
)

# Play mix in DAW
# System analyzes levels, dynamics, clipping
# Provides feedback: "Good dynamics, but watch the high end"

# Ask: "How's the bass level?"
# System: "Bass is well-balanced, sitting nicely in the mix"

summary = analyzer.end_session()
```

### Workflow 3: Songwriting Session

```python
from performance_analyzer import PerformanceAnalyzer

analyzer = PerformanceAnalyzer()

session = analyzer.start_session(
    performance_type='songwriting',
    audio_source='microphone',
    enable_voice=True
)

# Play ideas on instrument
# Talk through concepts
# System captures both audio and conversation

# Ask: "Does this melody work?"
# System analyzes pitch contour and provides feedback

# Ask: "Suggest a chord progression"
# System: "Based on your Progressive House style, try: Cmin - Ab - Eb - Bb"

summary = analyzer.end_session()
```

## Troubleshooting

### No Microphone Detected

```python
from audio_capture import test_audio_devices
engine = test_audio_devices()
# Lists available input devices
```

### Loopback Not Available

**Windows**: Enable Stereo Mix in Sound settings  
**macOS**: Install BlackHole virtual audio device  
**Linux**: Ensure PulseAudio monitor is available

### Speech Recognition Not Working

- Check internet connection (for Google STT)
- Verify microphone permissions
- Adjust ambient noise calibration:
  ```python
  recognizer.adjust_for_ambient_noise(source, duration=2)
  ```

### TTS Not Speaking

- Check system audio output
- Verify TTS engine installation:
  ```bash
  python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('test'); engine.runAndWait()"
  ```

## Privacy & Security

- **Local Processing**: All audio analysis runs locally (no cloud upload)
- **Optional Cloud STT**: Google Speech Recognition requires internet (can use offline Sphinx/Whisper)
- **Recordings**: Saved locally, never transmitted
- **Conversations**: Stored locally in JSON format
- **Configuration**: User controls all data retention settings

## Future Enhancements

### Planned Features
- Multi-language support
- Custom wake word training
- Advanced pitch correction suggestions
- Harmonic analysis and chord suggestions
- Rhythm and timing analysis
- Vocal range detection and recommendations
- Real-time transcription display
- Integration with DAW (MIDI output for detected pitches)
- Cloud sync for session history (optional)
- Mobile app companion

### Advanced Analysis
- Formant analysis for vocal coaching
- Articulation feedback for speech/singing
- Breath control analysis
- Vibrato detection and measurement
- Emotion detection in voice
- Accent analysis
- Performance anxiety detection

## Related Documentation

- `Cursor Docs/context/artist-context-integration.md` - Artist Context integration
- `tools/artist-context/README.md` - Artist Context System
- `tools/music-intelligence/README.md` - Music Intelligence subsystem
- `Cursor Docs/workflows/` - OS workflows

## License

Part of Flyover Studio OS - Internal use only.
