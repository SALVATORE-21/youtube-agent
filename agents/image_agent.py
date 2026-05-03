"""
image_agent.py — Generates scene images using OpenAI DALL-E 3.

Usage:
    from agents.image_agent import generate_images
    paths = generate_images("Your script here", "AI tools", count=4)
"""

from __future__ import annotations

import re
from pathlib import Path

import requests
from openai import OpenAI

from utils.config import OPENAI_API_KEY, OPENAI_MODEL, IMAGE_DIR


def generate_images(script: str, topic: str, count: int = 4) -> list[Path]:
    """
    Generate `count` vertical scene images based on the script using DALL-E 3.

    Args:
        script: The video script text.
        topic:  The video topic (used for prompt context).
        count:  Number of images to generate (default 4).

    Returns:
        List of Paths to the saved .png images.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)

    # Step 1: Use GPT to create vivid DALL-E prompts from the script
    scene_prompts = _get_scene_prompts(client, script, topic, count)

    # Step 2: Generate each image with DALL-E 3
    image_paths: list[Path] = []
    for i, prompt in enumerate(scene_prompts):
        try:
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1792",       # Vertical format for Shorts
                quality="standard",
                n=1,
            )
            image_url = response.data[0].url

            # Download and save
            img_data = requests.get(image_url, timeout=60).content
            img_path = IMAGE_DIR / f"scene_{i + 1}.png"
            img_path.write_bytes(img_data)
            image_paths.append(img_path)
        except Exception as e:
            print(f"  ⚠️  Failed to generate image {i + 1}: {e}")

    return image_paths


def _get_scene_prompts(client: OpenAI, script: str, topic: str, count: int) -> list[str]:
    """Use GPT to create DALL-E prompts from the script."""
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0.7,
        max_tokens=600,
        messages=[
            {
                "role": "system",
                "content": (
                    "You create vivid, detailed image prompts for DALL-E. "
                    "Each prompt MUST be highly meaningful, situational, and incident-based, "
                    "directly reflecting a specific action or scenario from the script to make it "
                    "incredibly easy for the audience to understand the story visually. "
                    "Describe a clear situation with people, actions, or specific environments. "
                    "No text or words in the images. Modern, clear, and relatable style."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Based on this script about '{topic}', create exactly {count} "
                    f"DALL-E image prompts. Each prompt should represent a specific progression "
                    f"of events or situations in the script so the audience can visually follow the story.\n\n"
                    f"Script:\n{script}\n\n"
                    f"Return ONLY the prompts, one per line, numbered 1-{count}."
                ),
            },
        ],
    )

    raw = (response.choices[0].message.content or "").strip()
    prompts: list[str] = []
    for line in raw.splitlines():
        line = re.sub(r"^\d+[\.\)]\s*", "", line.strip())
        if line:
            prompts.append(line)
    return prompts[:count]
