"""
config.py — Centralized configuration loader.

Reads all settings from the .env file and exposes them as module-level
constants so every agent can do:  `from utils.config import OPENAI_API_KEY`
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env from project root ─────────────────────────────
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env")

# ── API Keys ─────────────────────────────────────────────────
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

# ── Model / Voice defaults ───────────────────────────────────
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_VOICE: str = os.getenv("OPENAI_VOICE", "onyx")

# ── Video settings ───────────────────────────────────────────
VIDEO_WIDTH: int = int(os.getenv("VIDEO_WIDTH", "1080"))
VIDEO_HEIGHT: int = int(os.getenv("VIDEO_HEIGHT", "1920"))
VIDEO_FPS: int = int(os.getenv("VIDEO_FPS", "24"))
VIDEO_BG_COLOR: str = os.getenv("VIDEO_BG_COLOR", "#0f0f1a")

# ── Output directories (auto-created on import) ─────────────
OUTPUT_DIR: Path = _PROJECT_ROOT / "outputs"
AUDIO_DIR: Path = OUTPUT_DIR / "audio"
VIDEO_DIR: Path = OUTPUT_DIR / "videos"
IMAGE_DIR: Path = OUTPUT_DIR / "images"

for _dir in (AUDIO_DIR, VIDEO_DIR, IMAGE_DIR):
    _dir.mkdir(parents=True, exist_ok=True)


def validate_keys() -> list[str]:
    """Return a list of missing-but-required API key names."""
    missing = []
    if not OPENAI_API_KEY or OPENAI_API_KEY.startswith("sk-your"):
        missing.append("OPENAI_API_KEY")
    return missing
