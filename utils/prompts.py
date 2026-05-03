"""
prompts.py — All LLM prompt templates in one place.

Keeping prompts separate makes them easy to iterate on without
touching agent logic.
"""

# ─────────────────────────────────────────────────────────────
# Idea Agent
# ─────────────────────────────────────────────────────────────
IDEA_SYSTEM = (
    "You are a viral YouTube Shorts content strategist. "
    "You specialize in short-form content about AI tools, automation, "
    "productivity, and technology trends."
)

IDEA_USER = """\
Generate exactly {count} unique, viral YouTube Shorts video ideas about: "{topic}"

Requirements for each idea:
- Title must be attention-grabbing and under 60 characters
- Include a one-sentence hook that creates curiosity
- Target audience: tech-savvy professionals and students

Return the ideas as a numbered list in this exact format:
1. **Title**: <title>
   **Hook**: <hook>
2. **Title**: <title>
   **Hook**: <hook>
...and so on.
"""

# ─────────────────────────────────────────────────────────────
# Script Agent
# ─────────────────────────────────────────────────────────────
SCRIPT_SYSTEM = (
    "You are an expert YouTube Shorts scriptwriter. "
    "You write punchy, fast-paced scripts optimized for exactly 25-second vertical videos. "
    "Your scripts feel natural when read aloud and always keep viewers watching."
)

SCRIPT_USER = """\
Write a YouTube Shorts script about: "{topic}"

STRICT STRUCTURE (follow exactly):

[HOOK] (first 3 seconds — must stop the scroll)
Write 1 punchy sentence that creates instant curiosity or shock.

[BODY] (18 seconds — deliver the value)
Explain the main point clearly and concisely.
Use short sentences. Be conversational, not formal.
Include a surprising fact or insight if possible.

[CTA] (last 4 seconds — call to action)
End with a strong CTA: like, follow, comment, or share.

Rules:
- Total length: 50-70 words (exactly ~25 seconds when spoken)
- No emojis in the spoken script
- Write it exactly as it should be spoken aloud
- Do NOT include section labels like [HOOK] in the final script
- Just write the flowing script text, ready to be read by a voice actor
"""

# ─────────────────────────────────────────────────────────────
# Metadata Agent (bonus — generates title/description/tags)
# ─────────────────────────────────────────────────────────────
METADATA_SYSTEM = (
    "You are a YouTube SEO expert who writes metadata that maximizes "
    "discoverability for Shorts."
)

METADATA_USER = """\
Based on this script, generate YouTube Shorts metadata:

SCRIPT:
\"\"\"
{script}
\"\"\"

Return in this exact format:
TITLE: <catchy title, max 100 chars, include relevant keywords>
DESCRIPTION: <2-3 sentence description with keywords and hashtags>
TAGS: <comma-separated list of 8-12 relevant tags>
"""
