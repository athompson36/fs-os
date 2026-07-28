# Voice & Audio Interaction System - Architecture Diagram

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     FLYOVER STUDIO OS DASHBOARD                         │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                   Dashboard Controller                           │  │
│  │  - Toggle voice on/off                                          │  │
│  │  - Select audio source (mic/output/both)                        │  │
│  │  - Start/stop performance sessions                              │  │
│  │  - Configure preferences                                        │  │
│  └────────────────────┬────────────────────────────────────────────┘  │
└────────────────────────┼───────────────────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────────────────┐
        │      Voice Audio Config (JSON)             │
        │  - voice_enabled: true/false               │
        │  - audio_source: mic/output/both           │
        │  - stt_engine: google/sphinx/whisper       │
        │  - personalized_feedback: true/false       │
        └────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   PERFORMANCE ANALYZER                                  │
│                                                                         │
│  ┌──────────────────────────┐    ┌────────────────────────────────┐  │
│  │   Audio Capture Engine    │    │  Voice Interaction Manager    │  │
│  │                          │    │                                │  │
│  │  ┌─────────────────┐    │    │  ┌──────────────────────┐    │  │
│  │  │  Microphone     │────┼────┼──│ Speech Recognition   │    │  │
│  │  │   Input         │    │    │  │  (STT)              │    │  │
│  │  └─────────────────┘    │    │  │  - Google           │    │  │
│  │                          │    │  │  - Sphinx           │    │  │
│  │  ┌─────────────────┐    │    │  │  - Whisper          │    │  │
│  │  │  Computer       │────┼────┼──│                     │    │  │
│  │  │  Output         │    │    │  └──────────────────────┘    │  │
│  │  │  (Loopback)     │    │    │                                │  │
│  │  └─────────────────┘    │    │  ┌──────────────────────┐    │  │
│  │                          │    │  │ Text-to-Speech       │    │  │
│  │  ┌─────────────────┐    │    │  │  (TTS)              │    │  │
│  │  │  Real-Time      │    │    │  │  - pyttsx3          │    │  │
│  │  │  Analyzer       │    │    │  │  - gTTS             │    │  │
│  │  │  - RMS          │────┼────┼──│                     │    │  │
│  │  │  - Peak         │    │    │  └──────────────────────┘    │  │
│  │  │  - Pitch        │    │    │                                │  │
│  │  │  - Clipping     │    │    │  ┌──────────────────────┐    │  │
│  │  │  - Silence      │    │    │  │ Conversation         │    │  │
│  │  └─────────────────┘    │    │  │ Session              │    │  │
│  │                          │    │  │  - History          │    │  │
│  │  ┌─────────────────┐    │    │  │  - Context          │    │  │
│  │  │  Audio          │    │    │  │  - Timestamps       │    │  │
│  │  │  Recording      │    │    │  └──────────────────────┘    │  │
│  │  │  (WAV)          │    │    │                                │  │
│  │  └─────────────────┘    │    └────────────────────────────────┘  │
│  └──────────────────────────┘                                        │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │                 Artist Context Integration                        │ │
│  │  - Genre preferences ──────────> Personalized feedback           │ │
│  │  - Favorite techniques ────────> Coaching suggestions            │ │
│  │  - Creative goals ─────────────> Goal-oriented guidance          │ │
│  │  - Skill level ────────────────> Difficulty-appropriate advice   │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │                    Performance Session                            │ │
│  │  - Audio captures (WAV)                                          │ │
│  │  - Analysis results (JSON)                                       │ │
│  │  - Conversation transcript (JSON)                                │ │
│  │  - AI feedback and suggestions                                   │ │
│  └──────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────────────────┐
        │           Data Storage                      │
        │                                            │
        │  recordings/                               │
        │    └── performance_*.wav                   │
        │                                            │
        │  Cursor Docs/conversations/                │
        │    └── session_*.json                      │
        │                                            │
        │  Cursor Docs/performances/                 │
        │    └── performance_*.json                  │
        │                                            │
        │  Cursor Docs/context/                      │
        │    └── artist-context.json                 │
        └────────────────────────────────────────────┘
```

## Data Flow Diagram

```
User Speaks ────────────────────────────┐
                                         │
                                         ▼
                        ┌────────────────────────────┐
                        │   Microphone Input         │
                        └────────────────────────────┘
                                         │
                                         ▼
                        ┌────────────────────────────┐
                        │   Audio Capture Engine     │
                        │   (sounddevice)            │
                        └────────────────────────────┘
                                         │
                                         ▼
                ┌────────────────────────┴────────────────────────┐
                │                                                  │
                ▼                                                  ▼
┌───────────────────────────┐                    ┌───────────────────────────┐
│   Real-Time Analyzer      │                    │   Speech Recognition      │
│   - RMS/Peak              │                    │   (Google/Sphinx/Whisper) │
│   - Pitch Detection       │                    └───────────────────────────┘
│   - Clipping Detection    │                                 │
└───────────────────────────┘                                 │
                │                                              ▼
                │                               ┌──────────────────────────────┐
                │                               │   Transcribed Text           │
                │                               └──────────────────────────────┘
                │                                              │
                ▼                                              ▼
┌───────────────────────────┐              ┌──────────────────────────────────┐
│   Analysis Results        │              │   Response Generation            │
│   - Levels                │              │   (Context-Aware)                │
│   - Pitch Data            │              │                                  │
│   - Clipping Events       │──────────────│   Uses:                          │
└───────────────────────────┘              │   - Artist Context               │
                │                           │   - Analysis Results             │
                │                           │   - Conversation History         │
                │                           └──────────────────────────────────┘
                │                                              │
                │                                              ▼
                │                               ┌──────────────────────────────┐
                │                               │   Text-to-Speech             │
                │                               │   (pyttsx3/gTTS)             │
                │                               └──────────────────────────────┘
                │                                              │
                │                                              ▼
                │                               ┌──────────────────────────────┐
                │                               │   Spoken Response            │
                │                               └──────────────────────────────┘
                │                                              │
                ▼                                              ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                       Performance Session Data                           │
│                                                                          │
│   ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────┐ │
│   │  Audio Recording │  │  Analysis Results │  │  Conversation        │ │
│   │  (WAV)          │  │  (JSON)          │  │  Transcript (JSON)   │ │
│   └──────────────────┘  └──────────────────┘  └──────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
```

## Use Case Flow: Performance Session

```
1. USER INITIATES
   │
   ├─> Click "Start Performance Session" in Dashboard
   │   └─> Select performance type: "playing"
   │
2. SYSTEM SETUP
   │
   ├─> Load Artist Context (if exists)
   │   └─> Profile: genres, techniques, goals
   │
   ├─> Initialize Audio Capture
   │   └─> Device: Microphone
   │   └─> Sample Rate: 44.1kHz
   │   └─> Buffer: 2048 samples
   │
   ├─> Initialize Voice Interaction
   │   └─> STT Engine: Google
   │   └─> TTS Engine: pyttsx3
   │   └─> Enable continuous listening
   │
   └─> Start Real-Time Analyzer
       └─> Callback: Analysis on each buffer
   │
3. AI GREETING
   │
   └─> TTS: "Ready to analyze your Progressive House production. Start whenever you're ready."
   │
4. USER PERFORMS
   │
   ├─> Play instrument
   │   │
   │   ├─> Audio captured in real-time
   │   │   └─> Saved to buffer
   │   │
   │   ├─> Real-time analysis
   │   │   ├─> RMS: 0.32
   │   │   ├─> Peak: 0.87
   │   │   ├─> Pitch: 220.5 Hz (A3)
   │   │   └─> Clipping: No
   │   │
   │   └─> Feedback (if needed)
   │       └─> TTS: "Watch your levels - detecting clipping"
   │
5. USER ASKS QUESTION
   │
   ├─> User: "How's my timing?"
   │   │
   │   ├─> STT: Transcribe audio
   │   │   └─> Text: "How's my timing?"
   │   │   └─> Confidence: 0.92
   │   │
   │   ├─> Response Generation
   │   │   ├─> Analyze recent audio data
   │   │   ├─> Consider artist context
   │   │   └─> Generate response
   │   │
   │   └─> TTS: "Your timing is solid. Consider accentuating the downbeats more."
   │
6. USER ENDS SESSION
   │
   ├─> Click "End Performance Session"
   │   │
   │   ├─> Stop audio capture
   │   │   └─> Save WAV: recordings/performance_20260728_143022.wav
   │   │
   │   ├─> Generate session summary
   │   │   ├─> Duration: 323 seconds
   │   │   ├─> Average RMS: 0.28
   │   │   ├─> Peak: 0.87
   │   │   ├─> Average pitch: 220.5 Hz (A3)
   │   │   └─> Clipping events: 0
   │   │
   │   ├─> Generate personalized feedback
   │   │   └─> "Great session. Good dynamics, no clipping. Average pitch around A3. This would work well with your ambient synthesis approach."
   │   │
   │   ├─> TTS: Speak feedback
   │   │
   │   └─> Save session data
   │       ├─> Cursor Docs/conversations/session_*.json
   │       └─> Cursor Docs/performances/performance_*.json
   │
7. SESSION COMPLETE
   │
   └─> User reviews session data and recordings
```

## Component Interaction Matrix

```
┌──────────────────────┬──────────┬──────────┬──────────┬──────────┬──────────┐
│                      │  Audio   │  Voice   │  Perf    │  Artist  │Dashboard │
│                      │  Capture │  Inter   │  Analyzer│  Context │  Config  │
├──────────────────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│ Audio Capture        │    ─     │    ✓     │    ✓     │    ─     │    ✓     │
│                      │          │  (audio) │  (audio) │          │ (device) │
├──────────────────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│ Voice Interaction    │    ✓     │    ─     │    ✓     │    ✓     │    ✓     │
│                      │  (audio) │          │  (msgs)  │(profile) │ (config) │
├──────────────────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│ Performance Analyzer │    ✓     │    ✓     │    ─     │    ✓     │    ✓     │
│                      │  (start) │  (start) │          │(feedback)│ (start)  │
├──────────────────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│ Artist Context       │    ─     │    ✓     │    ✓     │    ─     │    ✓     │
│                      │          │(response)│(feedback)│          │ (enable) │
├──────────────────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│ Dashboard Config     │    ✓     │    ✓     │    ✓     │    ✓     │    ─     │
│                      │ (toggle) │ (toggle) │  (start) │  (load)  │          │
└──────────────────────┴──────────┴──────────┴──────────┴──────────┴──────────┘

Legend:
  ─  = No interaction
  ✓  = Direct interaction
  (x) = Type of interaction
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                        Python 3.8+                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Audio I/O:                     Voice Processing:                │
│  ├─ sounddevice                 ├─ SpeechRecognition            │
│  ├─ soundfile                   │  ├─ Google (online)           │
│  └─ numpy                       │  ├─ Sphinx (offline)          │
│                                  │  └─ Whisper (offline)         │
│  DSP:                           │                                │
│  ├─ numpy                       └─ pyttsx3 (TTS, offline)       │
│  └─ librosa (optional)             ├─ Native OS voices          │
│                                     └─ Configurable rate/volume │
│                                                                  │
│  Data:                          Integration:                     │
│  ├─ json                        ├─ Artist Context System        │
│  ├─ dataclasses                 │  └─ Personalized feedback     │
│  └─ pathlib                     │                                │
│                                  └─ Dashboard Controller         │
│  Threading:                        └─ Configuration management  │
│  ├─ threading                                                    │
│  ├─ queue                                                        │
│  └─ time                                                         │
└─────────────────────────────────────────────────────────────────┘
```

## Session State Machine

```
┌─────────┐
│  IDLE   │
└────┬────┘
     │
     │ start_session()
     │
     ▼
┌─────────────┐
│  STARTING   │ ─────> Initialize audio capture
└──────┬──────┘        Initialize voice interaction
       │               Load artist context
       │               Speak greeting
       │
       ▼
┌─────────────┐
│  ACTIVE     │ ◄─────┐
└──────┬──────┘        │
       │               │
       ├───> Capture audio
       ├───> Analyze audio (real-time)
       ├───> Listen for voice input
       ├───> Transcribe speech (STT)
       ├───> Generate response
       ├───> Speak response (TTS)
       │               │
       │ User continues performing
       └───────────────┘
       │
       │ end_session()
       │
       ▼
┌─────────────┐
│  ENDING     │ ─────> Stop audio capture
└──────┬──────┘        Generate summary
       │               Generate feedback
       │               Speak feedback
       │               Save session data
       │
       ▼
┌─────────┐
│  IDLE   │
└─────────┘
```

## Configuration Decision Tree

```
Start
  │
  ├─ Need voice interaction?
  │   ├─ Yes ─┐
  │   └─ No ──┼─> voice_enabled: false
  │           │
  │           ▼
  │   ┌─ Need internet?
  │   ├─ Yes ─┐
  │   └─ No ──┼─> stt_engine: sphinx
  │           │   tts_engine: pyttsx3
  │           │
  │           ▼
  │   ┌─ Prefer accuracy?
  │   ├─ Yes ─┐
  │   └─ No ──┼─> stt_engine: sphinx
  │           │   tts_engine: pyttsx3
  │           │
  │           ▼
  │           stt_engine: google
  │           tts_engine: gTTS
  │
  ├─ What to capture?
  │   ├─ Microphone ────> audio_source: microphone
  │   ├─ Computer output > audio_source: output
  │   └─ Both ──────────> audio_source: both
  │
  ├─ Privacy concerns?
  │   ├─ Yes ─┐
  │   └─ No ──┼─> save_recordings: true
  │           │   save_conversations: true
  │           │
  │           ▼
  │   ┌─ Save nothing?
  │   ├─ Yes ─┐
  │   └─ No ──┼─> save_recordings: true
  │           │   save_conversations: false
  │           │
  │           ▼
  │           save_recordings: false
  │           save_conversations: false
  │
  └─ Artist context exists?
      ├─ Yes ────> personalized_feedback: true
      └─ No ─────> personalized_feedback: false

Result: voice-audio-config.json
```

## Error Handling Flow

```
Audio Capture Error
  │
  ├─ Device not found
  │   └─> List available devices
  │       └─> Prompt user to select
  │
  ├─ Permission denied
  │   └─> Show system permission instructions
  │
  └─ Buffer overrun
      └─> Increase buffer size
          └─> Restart capture

Voice Recognition Error
  │
  ├─ Network error (Google STT)
  │   └─> Fallback to Sphinx
  │       └─> Notify user of offline mode
  │
  ├─ UnknownValueError
  │   └─> TTS: "Sorry, I didn't catch that. Can you repeat?"
  │       └─> Listen again
  │
  └─ RequestError
      └─> Fallback to offline engine
          └─> Log error

TTS Error
  │
  ├─ No audio output
  │   └─> Check system audio settings
  │       └─> Show error message
  │
  └─ Engine initialization failed
      └─> Try alternate engine
          └─> Fallback to text-only mode

Session Error
  │
  ├─ File write error
  │   └─> Check disk space
  │       └─> Retry with temp directory
  │
  └─ Out of memory
      └─> Reduce buffer size
          └─> Disable recording
              └─> Continue session
```
