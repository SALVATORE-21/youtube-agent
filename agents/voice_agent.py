"""
voice_agent.py — Converts scripts to speech using OpenAI TTS.

Usage:
    from agents.voice_agent import generate_voice
    audio_path = generate_voice("Hello world, this is a test.", "demo")
"""

from __future__ import annotations

import re
from pathlib import Path

from openai import OpenAI

from utils.config import OPENAI_API_KEY, OPENAI_VOICE, AUDIO_DIR


def generate_voice(
    text: str,
    filename: str = "voiceover",
    voice: str | None = None,
) -> Path:
    """
    Convert `text` to an MP3 file via the OpenAI Audio API.

    Args:
        text:             The script text to synthesize.
        filename:         Base filename (without extension).
        voice:            Override the default voice from .env.
                          Options: alloy, echo, fable, onyx, nova, shimmer

    Returns:
        Path to the saved .mp3 file.
    """
    vid = voice or OPENAI_VOICE
    
    # Initialize OpenAI client
    client = OpenAI(api_key=OPENAI_API_KEY)

    # Convert text to speech
    response = client.audio.speech.create(
        model="tts-1",
        voice=vid,  # type: ignore
        input=text
    )

    # Sanitize filename and save
    safe_name = _sanitize(filename)
    output_path = AUDIO_DIR / f"{safe_name}.mp3"
    
    # Write the response to file
    response.stream_to_file(output_path)

    return output_path


def _sanitize(name: str) -> str:
    """Convert an arbitrary string into a safe filename."""
    name = name.lower().strip()
    name = re.sub(r"[^\w\s-]", "", name)
    name = re.sub(r"[\s]+", "_", name)
    return name[:80]  # cap length
