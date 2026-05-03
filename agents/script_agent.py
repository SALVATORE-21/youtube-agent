"""
script_agent.py — Writes engaging 30-60s YouTube Shorts scripts via OpenAI.

Usage:
    from agents.script_agent import generate_script, generate_metadata
    script = generate_script("5 AI tools that will blow your mind")
    meta   = generate_metadata(script)
"""

from __future__ import annotations

from dataclasses import dataclass

from openai import OpenAI

from utils.config import OPENAI_API_KEY, OPENAI_MODEL
from utils.prompts import (
    SCRIPT_SYSTEM,
    SCRIPT_USER,
    METADATA_SYSTEM,
    METADATA_USER,
)


# ── Data Models ──────────────────────────────────────────────
@dataclass
class ScriptResult:
    """Holds the generated script text and estimated read-time."""
    topic: str
    script: str
    word_count: int
    estimated_seconds: float          # ~2.5 words/sec average speaking rate

    def __str__(self) -> str:
        return (
            f"─── Script for: {self.topic} ───\n"
            f"{self.script}\n"
            f"─── {self.word_count} words · ~{self.estimated_seconds:.0f}s ───"
        )


@dataclass
class VideoMetadata:
    """YouTube-ready metadata: title, description, tags."""
    title: str
    description: str
    tags: list[str]


# ── Script Generation ────────────────────────────────────────
def generate_script(topic: str) -> ScriptResult:
    """
    Generate a punchy 30-60 second script for a YouTube Short.

    The script follows the Hook → Body → CTA structure defined in
    prompts.py, but is returned as flowing prose (no section labels).
    """
    client = OpenAI(api_key=OPENAI_API_KEY)

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0.7,
        max_tokens=500,
        messages=[
            {"role": "system", "content": SCRIPT_SYSTEM},
            {"role": "user",   "content": SCRIPT_USER.format(topic=topic)},
        ],
    )

    script_text = (response.choices[0].message.content or "").strip()
    word_count = len(script_text.split())
    est_seconds = word_count / 2.5      # average speaking pace

    return ScriptResult(
        topic=topic,
        script=script_text,
        word_count=word_count,
        estimated_seconds=est_seconds,
    )


# ── Metadata Generation (bonus) ─────────────────────────────
def generate_metadata(script: str) -> VideoMetadata:
    """
    Generate SEO-optimized YouTube metadata from a finished script.
    Returns title, description, and tags.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0.5,
        max_tokens=400,
        messages=[
            {"role": "system", "content": METADATA_SYSTEM},
            {"role": "user",   "content": METADATA_USER.format(script=script)},
        ],
    )

    raw = (response.choices[0].message.content or "").strip()
    return _parse_metadata(raw)


def _parse_metadata(text: str) -> VideoMetadata:
    """Parse the structured metadata block from the LLM response."""
    title = description = ""
    tags: list[str] = []

    for line in text.splitlines():
        line = line.strip()
        if line.upper().startswith("TITLE:"):
            title = line.split(":", 1)[1].strip()
        elif line.upper().startswith("DESCRIPTION:"):
            description = line.split(":", 1)[1].strip()
        elif line.upper().startswith("TAGS:"):
            raw_tags = line.split(":", 1)[1].strip()
            tags = [t.strip() for t in raw_tags.split(",") if t.strip()]

    return VideoMetadata(title=title, description=description, tags=tags)
