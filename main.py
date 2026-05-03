#!/usr/bin/env python3
"""
main.py — Faceless YouTube Shorts Agent Orchestrator.

This is the entry point. It chains:
    Idea Generation → Script Writing → Voice Synthesis → Video Assembly

Usage:
    # Interactive mode (prompts for topic):
    python main.py

    # Direct topic via CLI argument:
    python main.py "AI productivity tools"

    # Batch mode — generate multiple videos at once:
    python main.py "AI tools" --batch 3

    # Skip idea generation, go straight to a specific topic:
    python main.py "5 AI tools that replace your entire team" --skip-ideas

    # Disable subtitles:
    python main.py "AI automation" --no-subtitles
"""

from __future__ import annotations

import sys
import time
import argparse
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich import box

from utils.config import validate_keys
from agents.idea_agent import generate_ideas
from agents.script_agent import generate_script, generate_metadata
from agents.voice_agent import generate_voice
from agents.image_agent import generate_images
from agents.video_agent import create_video

console = Console()


# ─────────────────────────────────────────────────────────────
# Pipeline
# ─────────────────────────────────────────────────────────────
def run_pipeline(
    topic: str,
    skip_ideas: bool = False,
    with_subtitles: bool = True,
    batch_count: int = 1,
) -> list[Path]:
    """
    Execute the full content-creation pipeline.

    Args:
        topic:          The niche / topic to create content about.
        skip_ideas:     If True, use `topic` directly as the video subject.
        with_subtitles: Burn subtitles into the video.
        batch_count:    Number of videos to generate in one run.

    Returns:
        List of Paths to the generated .mp4 files.
    """
    generated_videos: list[Path] = []
    timestamp = int(time.time())

    # ── Step 1: Idea Generation ──────────────────────────────
    if skip_ideas:
        topics = [topic] * batch_count
        console.print(
            f"\n⏭️  Skipping idea generation. Using topic directly: [bold cyan]{topic}[/]"
        )
    else:
        console.print(
            Panel(
                f"[bold]Generating {batch_count * 3} video ideas about:[/] [cyan]{topic}[/]",
                title="🧠 Step 1 — Idea Agent",
                border_style="bright_magenta",
            )
        )
        with _spinner("Brainstorming viral ideas..."):
            ideas = generate_ideas(topic, count=max(batch_count * 3, 10))

        if not ideas:
            console.print("[red]❌ No ideas generated. Check your API key and try again.[/]")
            return []

        # Display ideas in a table
        table = Table(title="Generated Ideas", box=box.ROUNDED, border_style="dim")
        table.add_column("#", style="bold yellow", width=4)
        table.add_column("Title", style="bold white")
        table.add_column("Hook", style="dim")
        for idea in ideas:
            table.add_row(str(idea.number), idea.title, idea.hook)
        console.print(table)

        # Pick the top N ideas for batch processing
        topics = [idea.title for idea in ideas[:batch_count]]
        console.print(f"\n✅ Selected [bold]{len(topics)}[/] topic(s) for video creation.\n")

    # ── Process each topic ───────────────────────────────────
    for idx, video_topic in enumerate(topics, start=1):
        console.rule(f"[bold bright_cyan]Video {idx}/{len(topics)}: {video_topic}")

        # ── Step 2: Script Writing ───────────────────────────
        console.print(
            Panel(
                f"Writing script for: [cyan]{video_topic}[/]",
                title="✍️  Step 2 — Script Agent",
                border_style="bright_green",
            )
        )
        with _spinner("Crafting an engaging script..."):
            result = generate_script(video_topic)

        console.print(f"\n[dim]{result.script}[/]\n")
        console.print(
            f"📝 {result.word_count} words · ~{result.estimated_seconds:.0f}s estimated\n"
        )

        # ── Step 2b: Metadata (bonus) ────────────────────────
        with _spinner("Generating YouTube metadata..."):
            meta = generate_metadata(result.script)

        console.print(f"  [bold]Title:[/]       {meta.title}")
        console.print(f"  [bold]Description:[/] {meta.description}")
        console.print(f"  [bold]Tags:[/]        {', '.join(meta.tags)}\n")

        # ── Step 3: Voice Synthesis ──────────────────────────
        console.print(
            Panel(
                "Converting script to speech via OPENAI",
                title="🎙️  Step 3 — Voice Agent",
                border_style="bright_yellow",
            )
        )
        audio_name = f"voice_{timestamp}_{idx}"
        with _spinner("Synthesizing voiceover..."):
            audio_path = generate_voice(result.script, filename=audio_name)

        console.print(f"  🔊 Audio saved → [green]{audio_path}[/]\n")

        # ── Step 4: Image Generation ────────────────────────
        console.print(
            Panel(
                "Generating AI scene images with DALL-E 3",
                title="🖼️  Step 4 — Image Agent",
                border_style="bright_cyan",
            )
        )
        with _spinner("Creating visuals (this takes ~30s)..."):
            scene_images = generate_images(
                script=result.script,
                topic=video_topic,
                count=4,
            )

        if scene_images:
            console.print(f"  🖼️  Generated {len(scene_images)} scene images\n")
        else:
            console.print("  ⚠️  No images generated — using solid background\n")

        # ── Step 5: Video Assembly ───────────────────────────
        console.print(
            Panel(
                "Assembling final 9:16 vertical video",
                title="🎬 Step 5 — Video Agent",
                border_style="bright_red",
            )
        )
        video_name = f"short_{timestamp}_{idx}"
        with _spinner("Rendering video (this may take a moment)..."):
            video_path = create_video(
                audio_path=audio_path,
                script_text=result.script,
                filename=video_name,
                images=scene_images if scene_images else None,
            )

        console.print(f"  🎥 Video saved → [green]{video_path}[/]\n")
        generated_videos.append(video_path)

        # Save metadata alongside the video
        meta_path = video_path.with_suffix(".meta.txt")
        meta_path.write_text(
            f"Title: {meta.title}\n"
            f"Description: {meta.description}\n"
            f"Tags: {', '.join(meta.tags)}\n"
            f"Script:\n{result.script}\n",
            encoding="utf-8",
        )

    return generated_videos


# ─────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────
def main() -> None:
    parser = argparse.ArgumentParser(
        description="🎬 Faceless YouTube Shorts Agent — Automate your content pipeline.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            '  python main.py "AI productivity tools"\n'
            '  python main.py "AI tools" --batch 3\n'
            '  python main.py "How ChatGPT works" --skip-ideas --no-subtitles\n'
        ),
    )
    parser.add_argument(
        "topic",
        nargs="?",
        default=None,
        help="Topic or niche for the YouTube Short(s).",
    )
    parser.add_argument(
        "--batch",
        type=int,
        default=1,
        help="Number of videos to generate (default: 1).",
    )
    parser.add_argument(
        "--skip-ideas",
        action="store_true",
        help="Skip idea generation; use the topic directly as the video subject.",
    )
    parser.add_argument(
        "--no-subtitles",
        action="store_true",
        help="Disable subtitle overlay on the video.",
    )

    args = parser.parse_args()

    # ── Banner ───────────────────────────────────────────────
    console.print(
        Panel(
            "[bold bright_white]Faceless YouTube Shorts Agent[/]\n"
            "[dim]Idea → Script → Voice → Video — fully automated[/]",
            border_style="bright_magenta",
            padding=(1, 4),
        )
    )

    # ── Validate API keys ────────────────────────────────────
    missing = validate_keys()
    if missing:
        console.print(
            f"[bold red]❌ Missing API keys in .env:[/] {', '.join(missing)}\n"
            "Please add them to the .env file and try again."
        )
        sys.exit(1)

    # ── Get topic ────────────────────────────────────────────
    topic = args.topic
    if not topic:
        topic = console.input("[bold cyan]Enter a topic or niche:[/] ").strip()
        if not topic:
            console.print("[red]No topic provided. Exiting.[/]")
            sys.exit(1)

    # ── Run ──────────────────────────────────────────────────
    try:
        videos = run_pipeline(
            topic=topic,
            skip_ideas=True,  # Always use the exact prompt directly
            with_subtitles=not args.no_subtitles,
            batch_count=args.batch,
        )
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠️  Interrupted by user.[/]")
        sys.exit(0)
    except Exception as exc:
        console.print(f"\n[bold red]❌ Pipeline error:[/] {exc}")
        raise

    # ── Summary ──────────────────────────────────────────────
    if videos:
        console.print(
            Panel(
                "\n".join(f"  📁 {v}" for v in videos),
                title="✅ All Done — Generated Videos",
                border_style="bright_green",
                padding=(1, 2),
            )
        )
    else:
        console.print("[yellow]No videos were generated.[/]")


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────
def _spinner(message: str):
    """Context manager that shows a Rich spinner while work is running."""
    return Progress(
        SpinnerColumn("dots"),
        TextColumn(f"[bold]{message}"),
        transient=True,
        console=console,
    )


if __name__ == "__main__":
    main()
