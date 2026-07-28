# Voice & Audio Interaction Workflow

## Overview

This workflow describes how to use the Voice & Audio Interaction System for performance analysis, mix feedback, and natural conversation with Flyover Studio OS.

## Prerequisites

### System Setup
1. **Install Dependencies**
   ```bash
   cd tools/voice-audio-interaction
   pip install -r requirements.txt
   ```

2. **Configure Audio Devices**
   - **Microphone**: Verify microphone is connected and working
   - **Output Capture** (optional): 
     - Windows: Enable "Stereo Mix"
     - macOS: Install BlackHole
     - Linux: Configure PulseAudio monitor

3. **Test Audio Setup**
   ```bash
   python -c "from audio_capture import test_audio_devices; test_audio_devices()"
   ```

4. **Test Voice Interaction**
   ```bash
   python -c "from voice_interaction import test_voice_interaction; test_voice_interaction()"
   ```

5. **Create Default Configuration**
   ```bash
   python dashboard_config.py
   ```

### Optional: Artist Context
For personalized feedback, ensure artist context exists:
```bash
ls "Cursor Docs/context/artist-context.json"
```

If not, run the artist context questionnaire first (see `tools/artist-context/README.md`).

## Workflow 1: Performance Analysis Session

### Use Case
Analyze your playing/singing with real-time feedback and AI coaching.

### Steps

1. **Start Session**
   ```python
   from performance_analyzer import PerformanceAnalyzer
   
   # Create analyzer
   analyzer = PerformanceAnalyzer()
   
   # Start session
   session = analyzer.start_session(
       performance_type='playing',  # or 'singing', 'practice', etc.
       audio_source='microphone',
       enable_voice=True,
       save_audio=True
   )
   ```

2. **Perform**
   - Play your instrument or sing
   - System monitors levels, pitch, and dynamics
   - Real-time warnings for clipping

3. **Ask Questions (Optional)**
   ```python
   # Mid-performance
   analyzer.ask_question(timeout=5.0)
   # Speak: "How's my timing?"
   # AI responds with feedback
   ```

4. **End Session**
   ```python
   summary = analyzer.end_session()
   ```
   - Receive comprehensive feedback
   - Session saved to `Cursor Docs/performances/`
   - Recording saved to `recordings/` (if enabled)

### Expected Output
```
=== Performance Session Started ===
Type: playing
Audio: microphone
Voice: Enabled
========================================

[Analyzing audio in real-time]

[FEEDBACK] Watch your levels - detecting clipping

You: How's my timing?
Assistant: Your timing is solid. Consider accentuating the downbeats more.

=== Performance Session Ended ===
Duration: 180.5 seconds
Feedback: Great session - 180.5 seconds of performance. Good level control - no clipping detected. Average pitch was around middle C. This would pair well with your ambient synthesis approach.
========================================

Session saved to: Cursor Docs/performances/performance_20260728_143022.json
```

## Workflow 2: Mix Analysis

### Use Case
Get AI feedback on your mix while playing it from your DAW.

### Steps

1. **Configure Audio Source**
   ```python
   from dashboard_config import DashboardController
   
   controller = DashboardController()
   controller.set_audio_source('output')  # Capture computer audio
   ```

2. **Start Session**
   ```python
   from performance_analyzer import PerformanceAnalyzer
   
   analyzer = PerformanceAnalyzer()
   session = analyzer.start_session(
       performance_type='mixing',
       audio_source='output',
       enable_voice=True
   )
   ```

3. **Play Mix in DAW**
   - System analyzes levels, dynamics, and frequency balance
   - Real-time clipping detection

4. **Ask Questions**
   - "How's the bass level?"
   - "Is there too much high end?"
   - "Suggest EQ adjustments"

5. **End Session**
   ```python
   summary = analyzer.end_session()
   ```

### Expected Output
```
Ready to analyze your mix.

[Analyzing DAW output]

[FEEDBACK] Watch your levels - detecting clipping on the high end

You: How's the bass?
Assistant: Bass is well-balanced, sitting nicely at -12 dB RMS. The low end has good presence without overwhelming the mix.

=== Session Ended ===
Feedback: 5-minute mix analysis. Detected clipping in 3 segments - consider reducing high-frequency content or master level. Overall dynamics are good. Based on your techno style, the energy level matches genre expectations.
```

## Workflow 3: Quick Voice Interaction

### Use Case
Ask quick questions without starting a full performance session.

### Steps

1. **Enable Voice**
   ```python
   from voice_interaction import VoiceInteractionManager
   
   manager = VoiceInteractionManager()
   manager.enable(use_wake_word=False)
   ```

2. **Ask Question**
   ```python
   manager.listen_and_respond(timeout=10.0)
   ```
   - Speak your question
   - Receive AI response

3. **Continuous Conversation (Optional)**
   ```python
   manager.continuous_conversation(max_duration=300)  # 5 minutes
   # Say "stop listening" to end
   ```

4. **Disable Voice**
   ```python
   manager.disable()
   ```

### Example Interactions
```
You: What BPM should I use for deep house?
AI: Deep house typically ranges from 120-125 BPM. Based on your library, you favor 122 BPM.

You: Suggest a synth for bass
AI: For your progressive house style, try a fat sawtooth with a low-pass filter. Apply subtle detuning for width.

You: What's my most-used plugin?
AI: You use Serum most frequently, followed by FabFilter Pro-Q 3. Both align well with your sound design focus.
```

## Workflow 4: Songwriting Session

### Use Case
Capture ideas and get feedback during songwriting.

### Steps

1. **Start Session**
   ```python
   from performance_analyzer import PerformanceAnalyzer
   
   analyzer = PerformanceAnalyzer()
   session = analyzer.start_session(
       performance_type='songwriting',
       audio_source='microphone',
       enable_voice=True,
       save_audio=True
   )
   ```

2. **Play/Sing Ideas**
   - Freely explore melodies, chords, lyrics
   - System captures audio and conversation

3. **Interact with AI**
   - "Does this melody work?"
   - "Suggest a chord progression"
   - "What key am I in?"
   - "Give me a rhyme for 'starlight'"

4. **End Session**
   ```python
   summary = analyzer.end_session()
   ```
   - All ideas saved
   - AI provides summary and next steps

### Example Session
```
Ready to analyze your songwriting.

[You play melody idea]

You: Does this melody work?
AI: The melody has good movement and strong melodic contour. Consider resolving to the tonic for a stronger ending. The average pitch suggests this would work well in C minor.

You: Suggest a chord progression in C minor
AI: Based on your progressive house style, try: Cmin - Ab - Eb - Bb. This creates tension and release. For variation, try: Cmin - Gmin - Ab - Eb.

[You play progression]

You: Perfect! That's the vibe.
AI: Excellent! The progression flows naturally. Your timing is solid. Ready to record this?

You: Yes, let me play it once more
AI: Recording this performance. Take your time.

[You play final version]

=== Session Ended ===
Feedback: Great 8-minute songwriting session. Captured 3 melodic ideas and 2 chord progressions. Based on your ambient and progressive house influences, these ideas align well with your style. Consider developing the second melody further.
```

## Workflow 5: Dashboard Control

### Use Case
Control voice/audio system from OS dashboard API.

### Steps

1. **Initialize Controller**
   ```python
   from dashboard_config import DashboardController
   
   controller = DashboardController()
   ```

2. **Configure Settings**
   ```python
   # Enable voice
   controller.toggle_voice(enabled=True)
   
   # Set audio source
   controller.set_audio_source('microphone')
   
   # Update configuration
   controller.update_config({
       'use_wake_word': True,
       'feedback_verbosity': 'detailed',
       'personalized_feedback': True
   })
   ```

3. **Start Session**
   ```python
   session_info = controller.start_performance_session('playing')
   # Returns: {'session_id', 'started_at', 'performance_type', ...}
   ```

4. **End Session**
   ```python
   summary = controller.end_performance_session()
   # Returns: {'session_id', 'duration', 'feedback_count', ...}
   ```

5. **Get Available Devices**
   ```python
   devices = controller.get_available_devices()
   # Returns: [{'index': 0, 'name': 'Microphone', ...}, ...]
   ```

## Best Practices

### Audio Quality
1. **Use Good Equipment**
   - Quality microphone or audio interface
   - Low-noise environment
   - Proper gain staging

2. **Avoid Clipping**
   - Set input gain conservatively
   - Leave headroom (-6 dB peak minimum)
   - System will warn about clipping

3. **Room Acoustics**
   - Minimize echo and reverb
   - Calibrate for ambient noise
   - Use directional microphone if possible

### Voice Interaction
1. **Speak Clearly**
   - Normal volume and pace
   - Enunciate clearly
   - Minimize background noise

2. **Use Natural Language**
   - Conversational phrasing
   - Don't overthink commands
   - Ask follow-up questions

3. **Wait for Response**
   - Give system time to process
   - Don't interrupt TTS playback
   - Use continuous mode for back-and-forth

### Session Management
1. **Name Sessions Clearly**
   - Use descriptive performance types
   - Sessions auto-saved with timestamps

2. **Review Sessions**
   - Check saved JSON for detailed metrics
   - Listen to recordings for playback
   - Track progress over time

3. **Clean Up Old Data**
   - Archive old recordings
   - Keep recent conversations
   - Export summaries before deletion

## Troubleshooting

### Issue: STT Not Recognizing Speech
**Solutions:**
- Check internet connection (Google STT)
- Speak louder and more clearly
- Reduce background noise
- Try different STT engine:
  ```python
  manager = VoiceInteractionManager(stt_engine='sphinx')  # Offline
  ```

### Issue: High Latency
**Solutions:**
- Use local engines:
  ```python
  manager = VoiceInteractionManager(
      stt_engine='sphinx',  # Local STT
      tts_engine='pyttsx3'  # Local TTS
  )
  ```
- Reduce buffer size (advanced):
  ```python
  stream = AudioStream(block_size=1024)  # Smaller buffer
  ```

### Issue: No Output Capture
**Solutions:**
- **Windows**: Enable Stereo Mix in Sound settings
- **macOS**: Install BlackHole virtual audio device
- **Linux**: Configure PulseAudio:
  ```bash
  pactl list sources | grep -i monitor
  ```

### Issue: TTS Voice Quality Poor
**Solutions:**
- Try different TTS engine:
  ```python
  manager = VoiceInteractionManager(tts_engine='gTTS')  # Google voices
  ```
- Configure pyttsx3 voice:
  ```python
  engine = pyttsx3.init()
  voices = engine.getProperty('voices')
  engine.setProperty('voice', voices[1].id)  # Try different voices
  ```

## Integration Examples

### Example 1: Daily Practice Routine
```python
from performance_analyzer import PerformanceAnalyzer
from artist_context import ArtistContextManager

# Load context
context = ArtistContextManager(Path("Cursor Docs/context/artist-context.json"))

# Create analyzer
analyzer = PerformanceAnalyzer(artist_context_manager=context)

# 30-minute practice session
session = analyzer.start_session(
    performance_type='guitar practice',
    enable_voice=True,
    save_audio=True
)

# Practice with AI coaching
# AI provides feedback based on your goals and weaknesses

summary = analyzer.end_session()
# AI: "Great practice! You're showing improvement in fingerpicking speed. Consider working on chord transitions next."
```

### Example 2: Mix Review with Team
```python
# Start session
analyzer = PerformanceAnalyzer()
session = analyzer.start_session('mixing', audio_source='output', enable_voice=True)

# Play mix
# Team members can ask questions verbally
# "How's the vocal level?"
# "Is the kick cutting through?"
# "Check the stereo width"

# AI provides objective analysis
# Session captures all feedback and conversation

summary = analyzer.end_session()
```

### Example 3: Vocal Warm-Up
```python
analyzer = PerformanceAnalyzer()
session = analyzer.start_session('vocal warmup', enable_voice=True)

# Sing scales, exercises
# AI monitors pitch accuracy
# Real-time feedback on range and tone

# Ask: "What's my vocal range today?"
# AI: "You're reaching from C3 to E5 today - full range available."

summary = analyzer.end_session()
```

## Related Workflows

- `Cursor Docs/workflows/artist-context-onboarding.md` - Initial setup for personalized feedback
- `Cursor Docs/workflows/project-intake.md` - Project management integration
- `tools/music-intelligence/README.md` - Advanced audio analysis features

## Configuration Reference

### Configuration File
`Cursor Docs/config/voice-audio-config.json`

### Key Settings
- `voice_enabled`: Enable/disable voice interaction
- `audio_source`: 'microphone', 'output', or 'both'
- `stt_engine`: 'google', 'sphinx', or 'whisper'
- `tts_engine`: 'pyttsx3' or 'gTTS'
- `use_wake_word`: Enable wake word activation
- `personalized_feedback`: Use artist context
- `save_recordings`: Save audio to disk
- `feedback_verbosity`: 'minimal', 'normal', or 'detailed'

### Data Locations
- Recordings: `recordings/`
- Conversations: `Cursor Docs/conversations/`
- Sessions: `Cursor Docs/performances/`
- Configuration: `Cursor Docs/config/voice-audio-config.json`
