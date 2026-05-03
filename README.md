# 🎬 Faceless YouTube Shorts Agent

A fully automated Python pipeline that generates YouTube Shorts content — from idea to finished video — using AI.

**Pipeline:** `Idea Generation → Script Writing → Voice Synthesis → Video Assembly`

---

## 📁 Project Structure

```
YouTubeAgent/
├── main.py                 # CLI orchestrator (entry point)
├── agents/
│   ├── idea_agent.py       # Generates viral video ideas via OpenAI
│   ├── script_agent.py     # Writes 30-60s scripts with Hook→Body→CTA
│   ├── voice_agent.py      # Converts scripts to speech via ElevenLabs
│   └── video_agent.py      # Assembles 9:16 vertical video with MoviePy
├── utils/
│   ├── config.py           # Centralized .env loader
│   └── prompts.py          # All LLM prompt templates
├── outputs/
│   ├── audio/              # Generated .mp3 voiceovers
│   └── videos/             # Final .mp4 videos + metadata
├── .env                    # API keys & settings
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1. Prerequisites

- **Python 3.10+**
- **FFmpeg** — required by MoviePy for video encoding
- **ImageMagick** — required by MoviePy for text rendering (subtitles)
- **OpenAI API key** — for idea & script generation
- **ElevenLabs API key** — for text-to-speech

#### Installing FFmpeg (Windows)

```powershell
# Option A: via winget
winget install FFmpeg

# Option B: via Chocolatey
choco install ffmpeg

# Option C: Download from https://ffmpeg.org/download.html and add to PATH
```

#### Installing ImageMagick (Windows)

```powershell
# via Chocolatey
choco install imagemagick

# Or download from https://imagemagick.org/script/download.php
# ⚠️ During install, check "Install legacy utilities (e.g. convert)"
```

### 2. Install Dependencies

```powershell
cd YouTubeAgent
pip install -r requirements.txt
```

### 3. Configure API Keys

Edit the `.env` file and add your real keys:

```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
ELEVENLABS_API_KEY=your-actual-elevenlabs-key-here
```

### 4. Run It

```powershell
# Single video with interactive topic prompt
python main.py

# Direct topic via CLI
python main.py "AI productivity tools"

# Batch mode — generate 3 videos at once
python main.py "AI tools" --batch 3

# Skip idea generation, use topic directly
python main.py "5 AI tools that replace your entire team" --skip-ideas

# Disable subtitle overlay
python main.py "AI automation" --no-subtitles
```

---

## 🧩 Agent Details

### 🧠 Idea Agent (`agents/idea_agent.py`)
- Generates 10 viral YouTube Shorts ideas for any topic
- Returns structured `VideoIdea` dataclasses with title + hook
- High temperature (0.9) for creative brainstorming

### ✍️ Script Agent (`agents/script_agent.py`)
- Writes 30-60 second scripts optimized for Shorts
- Enforces **Hook → Body → CTA** structure
- Also generates YouTube metadata (title, description, tags)

### 🎙️ Voice Agent (`agents/voice_agent.py`)
- Converts script text to MP3 via ElevenLabs REST API
- Configurable voice stability, similarity, and style
- Saves audio to `outputs/audio/`

### 🎬 Video Agent (`agents/video_agent.py`)
- Creates 9:16 (1080×1920) vertical video
- Dark gradient background with audio sync
- Proportionally-timed subtitle overlay
- Exports as MP4 (H.264 + AAC)

---

## 🎯 CLI Reference

```
usage: main.py [-h] [--batch N] [--skip-ideas] [--no-subtitles] [topic]

positional arguments:
  topic           Topic or niche for the YouTube Short(s)

options:
  --batch N       Number of videos to generate (default: 1)
  --skip-ideas    Skip idea generation; use topic directly
  --no-subtitles  Disable subtitle overlay on the video
```

---

## 🔧 Configuration

All settings live in `.env`:

| Variable | Description | Default |
|---|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key | — |
| `ELEVENLABS_API_KEY` | Your ElevenLabs API key | — |
| `ELEVENLABS_VOICE_ID` | Voice to use for TTS | `21m00Tcm4TlvDq8ikWAM` (Rachel) |
| `OPENAI_MODEL` | GPT model for text generation | `gpt-4o-mini` |
| `VIDEO_WIDTH` | Output video width | `1080` |
| `VIDEO_HEIGHT` | Output video height | `1920` |
| `VIDEO_FPS` | Frames per second | `24` |
| `VIDEO_BG_COLOR` | Background hex color | `#0f0f1a` |

---

## 📦 Output

Each run produces:
- `outputs/audio/voice_<timestamp>_<n>.mp3` — voiceover audio
- `outputs/videos/short_<timestamp>_<n>.mp4` — final video
- `outputs/videos/short_<timestamp>_<n>.meta.txt` — YouTube metadata (title, description, tags, script)

---

## ⚠️ Troubleshooting

| Issue | Fix |
|---|---|
| `MoviePy: ImageMagick not found` | Install ImageMagick and ensure `convert` is in PATH |
| `FFmpeg not found` | Install FFmpeg and add to PATH |
| `ElevenLabs 401 error` | Check your API key in `.env` |
| `OpenAI 429 rate limit` | Wait a moment and retry, or use a different model |
| Subtitles not appearing | ImageMagick may not be configured; video will still render without them |
