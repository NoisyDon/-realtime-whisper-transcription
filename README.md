# Real-Time System Audio Transcription with OpenAI Whisper

A fast, real-time system audio transcription program that captures and transcribes computer audio output using OpenAI Whisper locally (no API calls).

## Features

- **Real-time transcription** from system audio (speakers/computer output)
- **Native 48kHz audio processing** for maximum quality preservation
- **Hallucination reduction** with optimized Whisper parameters
- **Local processing** using OpenAI Whisper (no internet required)
- **WASAPI loopback** for capturing system audio on Windows
- **Silence-driven chunking** for optimal transcription accuracy
- **Energy-based Voice Activity Detection** tuned for system audio
- **Optimized for speed** with threading and efficient audio processing
- **Single runnable script** with all functionality included

## Installation

1. Clone or download this project
2. Install dependencies:

```bash
pip install -r requirements.txt
```

Or manually install:

```bash
pip install git+https://github.com/openai/whisper.git
pip install torch PyAudioWPatch numpy
```

## Usage

### Command Line Version:
```bash
python realtime_transcription.py
```

### GUI Version (Recommended):
```bash
python realtime_transcription_gui.py
```

**GUI Features:**
- **Real-time transcription display** with timestamps
- **Performance statistics** (uptime, chunks processed, words transcribed, processing rate)
- **Start/Stop control** - Easy start and stop buttons
- **Clear transcription** - Clear the display area
- **Copy to clipboard** - Copy all transcribed text

**Usage:**
- Play audio on your computer (music, videos, calls, etc.)
- Click "Start" to begin transcription
- Transcriptions will appear in real-time with timestamps
- Use "Stop" to pause, "Clear" to reset, "Copy to Clipboard" to save text

## Configuration

The script includes configurable constants at the top:

- `WHISPER_SAMPLE_RATE = 16000` - Whisper's internal processing rate
- `FRAME_MS = 30` - Frame duration (milliseconds)
- `MAX_WINDOW_MS = 5000` - Maximum audio window (milliseconds)
- `MIN_SILENCE_MS = 300` - Minimum silence to trigger transcription
- `SPEECH_PAD_MS = 200` - Padding added to speech chunks

## Hallucination Reduction Features

- **condition_on_previous_text=False** - Prevents context-based hallucinations
- **temperature=0** - Deterministic output for consistency
- **Repetition detection** - Filters out obviously repetitive text
- **Quality thresholds** - Skips low-confidence transcriptions

## How It Works

1. **System Audio Capture**: Uses WASAPI loopback to capture native 48kHz system audio
2. **Audio Processing**: Converts stereo to mono while preserving native sample rate
3. **Voice Activity Detection**: Uses energy-based detection optimized for system audio
4. **Chunking**: Buffers audio until silence or maximum window is reached
5. **Transcription**: Processes chunks with Whisper using hallucination reduction parameters
6. **Post-Processing**: Filters repetitive patterns and low-quality output
7. **Threading**: Separates audio capture from transcription for real-time performance

## Requirements

- Python 3.7+
- Windows 10/11 (WASAPI loopback support)
- ~1GB RAM for Whisper tiny model
- System audio playing (music, videos, calls, etc.)