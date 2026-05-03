# 🎬 Faceless YouTube Shorts Agent

A fully automated Python pipeline that generates YouTube Shorts content — from a single prompt to a finished, visually rich video — using AI.

**Pipeline:** `Script Writing → Voice Synthesis (OpenAI TTS) → Image Generation (DALL-E 3) → Video Assembly`

---

## 📁 Project Structure

```
YouTubeAgent/
├── main.py                 # CLI orchestrator (entry point)
├── agents/
│   ├── script_agent.py     # Writes ~25s scripts with Hook→Body→CTA
│   ├── voice_agent.py      # Converts scripts to speech via OpenAI TTS
│   ├── image_agent.py      # Generates situational background images via DALL-E 3
│   └── video_agent.py      # Assembles 9:16 video with Ken Burns zoom & subtitles
├── utils/
│   ├── config.py           # Centralized .env loader
│   └── prompts.py          # All LLM prompt templates
├── outputs/
│   ├── audio/              # Generated .mp3 voiceovers
│   ├── images/             # DALL-E 3 generated scene images
│   └── videos/             # Final .mp4 videos + YouTube metadata (.meta.txt)
├── .env                    # API keys & settings
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1. Prerequisites

- **Python 3.10+**
- **FFmpeg** — required by MoviePy for video encoding
- **OpenAI API key** — for script, voice, and image generation.

*(Note: ImageMagick is **not** required. This project uses Pillow for high-quality subtitle rendering.)*

#### Installing FFmpeg (Windows)

```powershell
# Option A: via winget
winget install FFmpeg

# Option B: via Chocolatey
choco install ffmpeg

# Option C: Download from https://ffmpeg.org/download.html and add to PATH
```

### 2. Install Dependencies

```powershell
cd YouTubeAgent
pip install -r requirements.txt
```

### 3. Configure API Keys

Edit the `.env` file and add your real OpenAI API key:

```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
```

### 4. Run It

The agent will take your prompt, generate a script, create a voiceover, generate situation-based images, and stitch it all together.

```powershell
# Provide your video topic or exact prompt:
python main.py "Scientists observing holographic neural connections forming in the air."

# Batch mode — generate multiple videos at once:
python main.py "AI tools" --batch 3

# Disable subtitle overlay:
python main.py "AI automation" --no-subtitles
```

---

## 🧩 Agent Details

### ✍️ Script Agent (`agents/script_agent.py`)
- Writes exactly ~25 second scripts (50-70 words) optimized for Shorts.
- Enforces **Hook → Body → CTA** structure.
- Auto-generates YouTube-ready title, description, and tags.

### 🎙️ Voice Agent (`agents/voice_agent.py`)
- Converts script text to MP3 via OpenAI's `tts-1` model.
- Uses the deep, engaging `onyx` voice by default.

### 🖼️ Image Agent (`agents/image_agent.py`)
- Generates 4 highly situational, incident-based scene images using DALL-E 3.
- Images are vertical (1024x1792) and directly match the script narrative to tell a visual story.

### 🎬 Video Agent (`agents/video_agent.py`)
- Assembles a 9:16 vertical video using MoviePy 2.x and Pillow.
- Applies a **Ken Burns zoom effect** to the DALL-E images to bring them to life.
- Burns proportionally-timed subtitles over a dark readability gradient.
- Exports as MP4 (H.264 + AAC).

---

## 🎯 CLI Reference

```
usage: main.py [-h] [--batch N] [--no-subtitles] [topic]

positional arguments:
  topic           Exact prompt, topic, or niche for the YouTube Short(s)

options:
  --batch N       Number of videos to generate (default: 1)
  --no-subtitles  Disable subtitle overlay on the video
```
*(Note: The `--skip-ideas` flag is now enabled by default to directly use your prompt.)*

---

## 🔧 Configuration

All settings live in `.env`:

| Variable | Description | Default |
|---|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key | — |
| `OPENAI_MODEL` | GPT model for text generation | `gpt-4o-mini` |
| `OPENAI_VOICE` | OpenAI TTS voice (alloy, echo, onyx, etc.) | `onyx` |
| `VIDEO_WIDTH` | Output video width | `1080` |
| `VIDEO_HEIGHT` | Output video height | `1920` |
| `VIDEO_FPS` | Frames per second | `24` |

---

## 📦 Output

Each run produces in the `outputs/` folder:
- `audio/voice_<timestamp>_<n>.mp3` — voiceover audio
- `images/scene_1.png` — generated background scenes
- `videos/short_<timestamp>_<n>.mp4` — final compiled short
- `videos/short_<timestamp>_<n>.meta.txt` — YouTube metadata ready to copy/paste

---

## ⚠️ Troubleshooting

| Issue | Fix |
|---|---|
| `FFmpeg not found` | Install FFmpeg and add to PATH |
| `OpenAI 429 rate limit` | Check your OpenAI account balance; wait a moment and retry. |
| `MoviePy / Pillow Errors` | Ensure you have installed the exact versions listed in `requirements.txt`. |
