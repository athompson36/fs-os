# Live Conversation Activation

## Default

**Live conversation is OFF by default.** The agent will not listen to the microphone until you:

1. Open **Settings → Live Conversation**
2. Turn on the master **Live Conversation** switch
3. Enable at least one activation mode

Config file: `Cursor Docs/config/voice-audio-config.json`

## Activation modes

| Mode | Description |
|------|-------------|
| **Natural conversation via name** | User-selected wake name (default name: `Studio`). Starts continuous back-and-forth when heard. |
| **Push-to-Talk** | Hold the **Hold to Talk** button in the Assistant panel. Enabled as an option by default (still requires master switch). |
| **Keyboard shortcut** | Configurable hotkey (default `Ctrl+Shift+Space`). Capture via Settings. |
| **External input device** | Footswitch, Stream Deck, gamepad, generic HID, or custom device ID. |
| **MIDI** | Note / CC / PC trigger with **MIDI Learn**. |
| **DMX** | Universe + channel trigger with **DMX Learn** (largest rising edge). |

## Dashboard UI

- Assistant panel shows **Voice Off** / **Voice Ready** / **Listening**
- **Hold to Talk** button (disabled until Live Conversation + Push-to-Talk are on)
- Settings tabs: **Assistant** (LLM) · **Live Conversation** (activation)

## API

| Endpoint | Purpose |
|----------|---------|
| `GET/POST /api/voice/config` | Read / update full voice config |
| `GET /api/voice/status` | Runtime activation status |
| `POST /api/voice/live-conversation` | Master switch `{enabled: bool}` |
| `POST /api/voice/ptt` | Push-to-talk `{active: bool}` |
| `POST /api/voice/midi/learn` | Arm MIDI Learn `{armed: bool}` |
| `POST /api/voice/midi/ingest` | Ingest MIDI message / complete learn |
| `POST /api/voice/dmx/learn` | Arm DMX Learn `{armed: bool}` |
| `POST /api/voice/dmx/ingest` | Ingest DMX frame / complete learn |

## Privacy

- No continuous listening unless Live Conversation + wake name (or other open mode) are explicitly enabled
- Learn modes clear when Live Conversation is turned off
- Recordings / transcripts remain opt-in via config flags
