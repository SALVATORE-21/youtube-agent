"""
idea_agent.py — Generates viral YouTube Shorts ideas via OpenAI.

Usage:
    from agents.idea_agent import generate_ideas
    ideas = generate_ideas("AI productivity tools", count=10)
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from openai import OpenAI

from utils.config import OPENAI_API_KEY, OPENAI_MODEL
from utils.prompts import IDEA_SYSTEM, IDEA_USER


# ── Data Model ───────────────────────────────────────────────
@dataclass
class VideoIdea:
    """A single video idea with title and hook."""
    number: int
    title: str
    hook: str

    def __str__(self) -> str:
        return f"{self.number}. {self.title}\n   Hook: {self.hook}"


# ── Core Function ────────────────────────────────────────────
def generate_ideas(topic: str, count: int = 10) -> list[VideoIdea]:
    """
    Ask GPT to brainstorm `count` viral Shorts ideas for `topic`.

    Returns a list of VideoIdea dataclass instances.
    Raises openai.APIError on upstream failures.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0.9,          # high creativity for brainstorming
        max_tokens=1500,
        messages=[
            {"role": "system", "content": IDEA_SYSTEM},
            {"role": "user",   "content": IDEA_USER.format(topic=topic, count=count)},
        ],
    )

    raw_text = response.choices[0].message.content or ""
    return _parse_ideas(raw_text)


# ── Parser ───────────────────────────────────────────────────
def _parse_ideas(text: str) -> list[VideoIdea]:
    """
    Parse the numbered list returned by the LLM into VideoIdea objects.

    Expected format per idea:
        1. **Title**: Some catchy title
           **Hook**: One-liner hook
    """
    ideas: list[VideoIdea] = []

    # Split on numbered lines (e.g., "1.", "2.", …)
    blocks = re.split(r"\n(?=\d+\.)", text.strip())

    for block in blocks:
        # Extract the number
        num_match = re.match(r"(\d+)\.", block)
        if not num_match:
            continue
        number = int(num_match.group(1))

        # Extract title
        title_match = re.search(r"\*\*Title\*\*:\s*(.+)", block)
        title = title_match.group(1).strip() if title_match else "Untitled"

        # Extract hook
        hook_match = re.search(r"\*\*Hook\*\*:\s*(.+)", block)
        hook = hook_match.group(1).strip() if hook_match else ""

        ideas.append(VideoIdea(number=number, title=title, hook=hook))

    return ideas
