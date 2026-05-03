"""
video_agent.py — Assembles the final 9:16 vertical video with MoviePy 2.x.

Uses Pillow for all text rendering (no ImageMagick required).
Supports AI-generated background images with Ken Burns zoom effect.

Usage:
    from agents.video_agent import create_video
    video_path = create_video(audio_path, script_text, "my_video", images=[...])
"""

from __future__ import annotations

import re
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from moviepy import VideoClip, AudioFileClip

from utils.config import VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, VIDEO_DIR


def create_video(
    audio_path: Path | str,
    script_text: str,
    filename: str = "short",
    images: list[Path] | None = None,
) -> Path:
    """
    Build a 9:16 vertical video from audio, images, and subtitles.

    Args:
        audio_path:  Path to the .mp3 voiceover.
        script_text: The script (used for subtitle overlay).
        filename:    Base name for the output file.
        images:      List of background image paths (from DALL-E).

    Returns:
        Path to the rendered .mp4 file.
    """
    audio_path = Path(audio_path)
    audio = AudioFileClip(str(audio_path))
    duration = audio.duration

    # Load background images into memory
    bg_images = _load_images(images) if images else None

    # Prepare timed subtitle chunks
    chunks = _prepare_subtitle_chunks(script_text, duration)

    # Build each frame on-the-fly (Pillow renders text — no ImageMagick)
    def make_frame(t):
        # Background: AI image with zoom, or solid dark color
        if bg_images:
            frame = _zoomed_background(bg_images, t, duration)
        else:
            frame = np.full(
                (VIDEO_HEIGHT, VIDEO_WIDTH, 3), [15, 15, 26], dtype=np.uint8
            )

        img = Image.fromarray(frame)

        # Dark gradient at bottom for subtitle readability
        img = _add_bottom_gradient(img)

        # Subtitle overlay
        current_text = _current_subtitle(chunks, t)
        if current_text:
            img = _render_subtitle(img, current_text)

        return np.array(img)

    video = VideoClip(make_frame, duration=duration)
    video = video.with_audio(audio)

    safe_name = _sanitize(filename)
    output_path = VIDEO_DIR / f"{safe_name}.mp4"

    video.write_videofile(
        str(output_path),
        fps=VIDEO_FPS,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=4,
        logger="bar",
    )

    audio.close()
    video.close()
    return output_path


# ─── Image helpers ────────────────────────────────────────────

def _load_images(paths: list[Path]) -> list[np.ndarray]:
    """Load images, resize to video dimensions, return as numpy arrays."""
    imgs = []
    for p in paths:
        try:
            im = Image.open(p).convert("RGB")
            im = im.resize((VIDEO_WIDTH, VIDEO_HEIGHT), Image.LANCZOS)
            imgs.append(np.array(im))
        except Exception:
            pass
    return imgs or None


def _zoomed_background(
    images: list[np.ndarray], t: float, duration: float
) -> np.ndarray:
    """Return the current background frame with a slow Ken Burns zoom."""
    n = len(images)
    per_image = duration / n
    idx = min(int(t / per_image), n - 1)
    img_arr = images[idx]

    # Zoom: 1.0 → 1.08 over each image's screen time
    local_t = (t % per_image) / per_image
    zoom = 1.0 + 0.08 * local_t

    h, w = img_arr.shape[:2]
    new_h, new_w = int(h * zoom), int(w * zoom)

    pil = Image.fromarray(img_arr).resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - w) // 2
    top = (new_h - h) // 2
    pil = pil.crop((left, top, left + w, top + h))
    return np.array(pil)


def _add_bottom_gradient(img: Image.Image) -> Image.Image:
    """Semi-transparent dark gradient over the bottom 40% for readability."""
    w, h = img.size
    gradient = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(gradient)
    grad_h = int(h * 0.4)
    for y in range(grad_h):
        alpha = int(160 * (y / grad_h))
        draw.line(
            [(0, h - grad_h + y), (w, h - grad_h + y)],
            fill=(0, 0, 0, alpha),
        )
    return Image.alpha_composite(img.convert("RGBA"), gradient).convert("RGB")


# ─── Subtitle helpers ────────────────────────────────────────

def _prepare_subtitle_chunks(
    text: str, duration: float
) -> list[tuple[float, float, str]]:
    """Split script into timed (start, end, text) chunks."""
    clean = re.sub(r"\s+", " ", text).strip()
    chunks = textwrap.wrap(clean, width=38)
    if not chunks:
        return []

    word_counts = [len(c.split()) for c in chunks]
    total_words = sum(word_counts)

    timed: list[tuple[float, float, str]] = []
    cur = 0.0
    for chunk, wc in zip(chunks, word_counts):
        dur = (wc / total_words) * duration if total_words else 1.0
        timed.append((cur, cur + dur, chunk))
        cur += dur
    return timed


def _current_subtitle(
    chunks: list[tuple[float, float, str]], t: float
) -> str | None:
    """Return the subtitle text for time t, or None."""
    for start, end, text in chunks:
        if start <= t < end:
            return text
    return None


def _render_subtitle(img: Image.Image, text: str) -> Image.Image:
    """Burn a styled subtitle onto the frame using Pillow."""
    draw = ImageDraw.Draw(img)
    w, h = img.size

    # Load font
    font = _get_font(52)

    # Measure text
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (w - tw) // 2
    y = int(h * 0.73)

    # Semi-transparent rounded background box
    pad = 18
    box = [x - pad, y - pad, x + tw + pad, y + th + pad]
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rounded_rectangle(box, radius=14, fill=(0, 0, 0, 180))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    # Re-acquire draw context after composite
    draw = ImageDraw.Draw(img)

    # Text outline for crisp readability
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            if dx or dy:
                draw.text((x + dx, y + dy), text, font=font, fill=(0, 0, 0))

    # White text
    draw.text((x, y), text, font=font, fill=(255, 255, 255))
    return img


def _get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Try to load Arial, fall back to Pillow default."""
    for path in ("arial.ttf", "C:/Windows/Fonts/arial.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


# ─── Misc helpers ─────────────────────────────────────────────

def _sanitize(name: str) -> str:
    name = name.lower().strip()
    name = re.sub(r"[^\w\s-]", "", name)
    name = re.sub(r"[\s]+", "_", name)
    return name[:80]
