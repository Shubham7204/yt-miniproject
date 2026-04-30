"""
Prompt Engineering Layer
========================
This module is responsible for ALL prompt construction.
Raw user input NEVER goes directly to Gemini — it is always
passed through a structured builder that enforces:
  - Correct composition rules
  - YouTube-optimized visual design patterns
  - Variation logic for multiple outputs
  - Instruction injection for edit mode
"""

import logging
from typing import Optional
from app.core.constants import Niche, Tone, VariationStrength

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────────────────
# Niche-specific visual context
# ──────────────────────────────────────────────────────────────────────────────

NICHE_VISUAL_CONTEXT = {
    Niche.TECH: {
        "color_palette": "electric blue, neon cyan, dark backgrounds, white text",
        "common_subjects": "laptops, code screens, robots, futuristic interfaces",
        "style_notes": "clean, modern, high-tech, matrix-like overlays",
    },
    Niche.FINANCE: {
        "color_palette": "gold, green, deep navy, black",
        "common_subjects": "money, charts, suits, dollar signs",
        "style_notes": "professional but dramatic, wealth signals, upward arrows",
    },
    Niche.TRAVEL: {
        "color_palette": "warm oranges, vivid blues, golden hour lighting",
        "common_subjects": "landmarks, maps, passports, landscapes",
        "style_notes": "cinematic wide shots, vibrant outdoor lighting",
    },
    Niche.FITNESS: {
        "color_palette": "bright orange, red, black, white",
        "common_subjects": "muscles, gym equipment, transformation shots",
        "style_notes": "high contrast, dynamic poses, dramatic lighting",
    },
    Niche.GAMING: {
        "color_palette": "purple, neon green, dark with glowing accents",
        "common_subjects": "game characters, controllers, screens, reactions",
        "style_notes": "explosive effects, bold outlines, cartoon energy",
    },
    Niche.COOKING: {
        "color_palette": "warm reds, earthy tones, golden browns",
        "common_subjects": "plated food, close-up textures, chef hands",
        "style_notes": "appetizing, warm lighting, food close-ups",
    },
    Niche.EDUCATION: {
        "color_palette": "yellow, blue, white, clean backgrounds",
        "common_subjects": "books, lightbulbs, infographic elements",
        "style_notes": "clear, organized, informative visual hierarchy",
    },
    Niche.ENTERTAINMENT: {
        "color_palette": "vibrant mixed, high saturation",
        "common_subjects": "reactions, celebrities, pop culture references",
        "style_notes": "energetic, meme-adjacent, expressive faces",
    },
    Niche.BUSINESS: {
        "color_palette": "dark navy, white, gold accents",
        "common_subjects": "offices, handshakes, charts, entrepreneurs",
        "style_notes": "authoritative, clean, aspirational",
    },
    Niche.LIFESTYLE: {
        "color_palette": "pastel, airy, warm neutrals",
        "common_subjects": "people, products, daily activities",
        "style_notes": "aspirational, clean composition, lifestyle photography",
    },
}

TONE_MODIFIERS = {
    Tone.CLICKBAIT: "exaggerated expressions, dramatic contrast, shock-value composition, bold question or exclamation text",
    Tone.SERIOUS: "authoritative composition, muted urgency, professional lighting, clean typography",
    Tone.FUNNY: "over-the-top expressions, meme-style layout, bright colors, comedic exaggeration",
    Tone.EDUCATIONAL: "structured layout, infographic elements, clean visual hierarchy, informative",
    Tone.MOTIVATIONAL: "uplifting lighting, strong subject presence, inspirational color palette, forward-motion feel",
    Tone.SHOCKING: "split-second surprise composition, extreme contrast, red accents, jaw-drop expression",
}

# Variation deltas applied per thumbnail index (0–3)
VARIATION_MATRICES = {
    VariationStrength.SUBTLE: [
        "slightly warmer color temperature, same composition",
        "slightly cooler tones, same layout with minor text repositioning",
        "marginally higher contrast, same subject placement",
        "slightly different background texture, same foreground",
    ],
    VariationStrength.MEDIUM: [
        "dynamic left-to-right composition, bold background",
        "centered subject with dramatic vignette, different color scheme",
        "rule-of-thirds layout, contrasting accent colors",
        "split-screen style, two contrasting elements side by side",
    ],
    VariationStrength.STRONG: [
        "completely different background — dark and moody, high-contrast",
        "bright and saturated background, minimal text, strong subject",
        "cinematic wideshot composition, muted palette with single accent color",
        "close-up face-focused shot, emotion-forward, minimal background",
    ],
}


# ──────────────────────────────────────────────────────────────────────────────
# Core prompt builder
# ──────────────────────────────────────────────────────────────────────────────

def build_base_prompt(
    idea: str,
    topic: str,
    niche: Niche,
    tone: Tone,
    audience: str,
    include_face: bool,
    include_text: bool,
    thumbnail_text: Optional[str],
    variation_index: int = 0,
    variation_strength: VariationStrength = VariationStrength.MEDIUM,
) -> str:
    """
    Build a fully structured thumbnail generation prompt for a single variation.
    Every parameter is intentional — do NOT simplify or collapse this function.
    """
    niche_ctx = NICHE_VISUAL_CONTEXT.get(niche, NICHE_VISUAL_CONTEXT[Niche.TECH])
    tone_mod = TONE_MODIFIERS.get(tone, TONE_MODIFIERS[Tone.CLICKBAIT])
    variation_note = VARIATION_MATRICES[variation_strength][variation_index % 4]

    face_instruction = (
        "Include a person with an exaggerated, highly expressive emotional reaction — "
        "shock, excitement, or disbelief — face prominently visible, eyes wide."
        if include_face
        else "No people or faces. Focus on objects, scenes, or abstract visuals."
    )

    if include_text:
        text_val = thumbnail_text if thumbnail_text else _derive_thumbnail_text(idea, tone)
        text_instruction = f"""Text Overlay:
- Primary text: "{text_val}"
- Font style: ultra-bold, thick stroke, 100% readable at small sizes
- Font weight: black/heavy weight — not thin or regular
- Text placement: {_text_placement_for_variation(variation_index)}
- Text color: {_text_color_for_niche(niche)} with dark/light outline for contrast
- Text size: large — occupies 25–40% of frame height
- Text effect: slight drop shadow or outline glow"""
    else:
        text_instruction = "Text Overlay: None — purely visual thumbnail, no text at all."

    prompt = f"""Generate a high-conversion YouTube thumbnail image. This is for a real YouTube channel.

=== VIDEO CONTEXT ===
Idea: {idea}
Topic: {topic}
Niche: {niche.value}
Target Audience: {audience}
Tone: {tone.value}

=== VISUAL DESIGN ===
Color Palette: {niche_ctx["color_palette"]}
Common Visual Subjects: {niche_ctx["common_subjects"]}
Style Notes: {niche_ctx["style_notes"]}
Tone Modifiers: {tone_mod}

=== COMPOSITION RULES ===
- Aspect ratio: 16:9 (widescreen YouTube format — CRITICAL)
- Rule of thirds: primary subject on left or right third
- Visual hierarchy: one clear focal point that draws the eye instantly
- Background: {_background_for_niche_and_tone(niche, tone)}
- Lighting: high contrast, cinematic — no flat or overexposed areas
- Saturation: vivid, punchy — not desaturated or muted
- Edges: clean, sharp — no blurry subjects

=== SUBJECT ===
{face_instruction}

=== TEXT ===
{text_instruction}

=== THIS VARIATION (Variation {variation_index + 1} of 4) ===
Layout twist for this version: {variation_note}

=== QUALITY REQUIREMENTS ===
- Resolution feel: sharp, 4K-quality render
- Professional design — this must look like it was made by a top YouTube designer
- Clickbait visual energy WITHOUT being misleading
- Must stand out in a crowded YouTube feed at thumbnail size
- No watermarks, no borders, no framing artifacts
- Modern YouTube aesthetic (2024–2025 style)

Output: A single 16:9 thumbnail image only. No text description. No explanation. Just the image."""

    return prompt


def build_youtube_inspiration_prompt(
    idea: str,
    channel_style_description: str,
    niche: Optional[Niche],
    tone: Optional[Tone],
    variation_index: int = 0,
) -> str:
    """Prompt that uses a described YouTube channel style as creative reference."""
    niche = niche or Niche.ENTERTAINMENT
    tone = tone or Tone.CLICKBAIT
    variation_note = VARIATION_MATRICES[VariationStrength.MEDIUM][variation_index % 4]

    return f"""Generate a high-conversion YouTube thumbnail image.

=== CREATOR STYLE REFERENCE ===
Analyze and be inspired by this creator's thumbnail style:
{channel_style_description}

IMPORTANT: Do NOT copy or reproduce the reference. Use it only as stylistic inspiration.
Create something ORIGINAL that captures the same energy and visual language.

=== VIDEO CONCEPT ===
Idea: {idea}
Niche: {niche.value}
Tone: {tone.value}

=== STYLE EXTRACTION (apply these from the reference) ===
- Replicate the general color energy and contrast level
- Match the typography boldness and placement approach
- Reflect the composition style (close-up face vs wide vs object-focused)
- Mirror the emotional intensity of the thumbnails

=== COMPOSITION RULES ===
- Aspect ratio: 16:9 (CRITICAL)
- High contrast, vivid colors, strong focal point
- Bold text overlay matching creator's style
- Modern YouTube aesthetic

=== THIS VARIATION (Variation {variation_index + 1} of 4) ===
Layout twist: {variation_note}

Output: A single 16:9 thumbnail image only. No explanation."""


def build_image_inspiration_prompt(
    idea: str,
    variation_index: int = 0,
) -> str:
    """Prompt that uses an uploaded reference image for inspiration."""
    variation_note = VARIATION_MATRICES[VariationStrength.MEDIUM][variation_index % 4]

    return f"""You are given a reference thumbnail image. Use it for stylistic inspiration ONLY.

=== TASK ===
Generate a NEW, ORIGINAL YouTube thumbnail based on this concept: "{idea}"

=== REFERENCE IMAGE ANALYSIS (apply to new design) ===
- Study the color palette and replicate the overall color temperature
- Note the layout and composition — apply the same spatial logic
- Observe text placement, font weight, and contrast approach
- Identify the emotional tone and energy — match it

=== STRICT RULES ===
- Do NOT copy the reference image
- Do NOT include any elements from the reference directly
- Create entirely new original content
- The output must be 100% unique

=== COMPOSITION ===
- Aspect ratio: 16:9 (CRITICAL)
- High contrast, saturated, clear focal point
- Bold text if applicable
- Professional YouTube quality

=== THIS VARIATION (Variation {variation_index + 1} of 4) ===
Layout twist: {variation_note}

Output: A single 16:9 thumbnail image only. No explanation."""


def build_edit_prompt(
    previous_prompt: str,
    edit_instruction: str,
    variation_index: int = 0,
) -> str:
    """
    Takes the original prompt and injects edit instructions as modifications.
    Parses natural language instructions into structured design directives.
    """
    parsed_edits = _parse_edit_instruction(edit_instruction)
    variation_note = VARIATION_MATRICES[VariationStrength.SUBTLE][variation_index % 4]

    return f"""Regenerate this YouTube thumbnail with specific design modifications applied.

=== ORIGINAL DESIGN SPECIFICATION ===
{previous_prompt}

=== MODIFICATIONS TO APPLY ===
The user has requested the following changes. Apply them precisely:
{parsed_edits}

=== EDIT RULES ===
- Keep ALL unmentioned elements exactly the same
- Only change what is explicitly requested
- Maintain 16:9 aspect ratio
- Maintain overall composition quality and YouTube aesthetic

=== THIS VARIATION (Variation {variation_index + 1} of 4) ===
Minor layout nuance: {variation_note}

Output: A single 16:9 thumbnail image only. No explanation."""


def build_regenerate_prompt(
    previous_prompt: str,
    variation_strength: VariationStrength,
    variation_index: int = 0,
) -> str:
    """Creates a fresh variation of a previous generation."""
    variation_note = VARIATION_MATRICES[variation_strength][variation_index % 4]
    strength_instruction = {
        VariationStrength.SUBTLE: "Keep 90% of the design the same. Only minor tweaks.",
        VariationStrength.MEDIUM: "Keep the core concept but change composition, colors, or text placement.",
        VariationStrength.STRONG: "Use the concept only — completely reimagine the visual design.",
    }[variation_strength]

    return f"""Regenerate this YouTube thumbnail with creative variation.

=== ORIGINAL DESIGN ===
{previous_prompt}

=== VARIATION INSTRUCTION ===
Variation strength: {variation_strength.value.upper()}
Rule: {strength_instruction}

=== THIS SPECIFIC VARIATION (Variation {variation_index + 1} of 4) ===
{variation_note}

Output: A single 16:9 thumbnail image only. No explanation."""


# ──────────────────────────────────────────────────────────────────────────────
# Private helpers
# ──────────────────────────────────────────────────────────────────────────────

def _derive_thumbnail_text(idea: str, tone: Tone) -> str:
    """Auto-generate thumbnail text from idea when none is provided."""
    idea_upper = idea.upper()
    if tone == Tone.CLICKBAIT:
        return f"YOU WON'T BELIEVE THIS"
    elif tone == Tone.SHOCKING:
        return f"THIS CHANGED EVERYTHING"
    elif tone == Tone.MOTIVATIONAL:
        return f"THIS WILL CHANGE YOUR LIFE"
    elif tone == Tone.FUNNY:
        return f"😂 WAIT FOR IT..."
    elif tone == Tone.EDUCATIONAL:
        short = " ".join(idea.split()[:4]).upper()
        return f"HOW TO {short}"
    else:
        words = idea.split()[:3]
        return " ".join(words).upper()


def _text_placement_for_variation(variation_index: int) -> str:
    placements = ["bottom-left", "top-right", "centered", "left side, vertically centered"]
    return placements[variation_index % 4]


def _text_color_for_niche(niche: Niche) -> str:
    colors = {
        Niche.TECH: "bright white or electric cyan",
        Niche.FINANCE: "gold or bright white",
        Niche.TRAVEL: "bright white with warm orange shadow",
        Niche.FITNESS: "bright orange or electric white",
        Niche.GAMING: "neon green or electric purple",
        Niche.COOKING: "white with warm shadow",
        Niche.EDUCATION: "bold yellow or white",
        Niche.ENTERTAINMENT: "bright white or hot pink",
        Niche.BUSINESS: "white or gold",
        Niche.LIFESTYLE: "white or soft peach",
    }
    return colors.get(niche, "bright white")


def _background_for_niche_and_tone(niche: Niche, tone: Tone) -> str:
    if tone == Tone.CLICKBAIT:
        return "dramatic, high-contrast gradient or bold solid color with subtle texture"
    if tone == Tone.SERIOUS:
        return "dark, professional — deep navy or charcoal with subtle gradient"
    if tone == Tone.FUNNY:
        return "bright, saturated background — solid bold color or fun pattern"
    niche_bgs = {
        Niche.TECH: "dark space-like background with blue/cyan glows",
        Niche.FINANCE: "deep dark navy or black with gold accents",
        Niche.TRAVEL: "outdoor/landmark scenic background, golden hour",
        Niche.FITNESS: "gym environment or black with orange gradient",
        Niche.GAMING: "game world or dark purple with neon glows",
    }
    return niche_bgs.get(niche, "bold gradient, high contrast")


def _parse_edit_instruction(instruction: str) -> str:
    """
    Converts natural language edit instructions into structured design directives.
    E.g. "make text bigger and background red" → structured bullet points.
    """
    instruction_lower = instruction.lower()
    directives = []

    # Text size
    if any(x in instruction_lower for x in ["text bigger", "larger text", "bigger text", "increase text", "text larger"]):
        directives.append("- INCREASE TEXT SIZE: Make all text overlay significantly larger — text should occupy 30-40% of frame height")
    if any(x in instruction_lower for x in ["text smaller", "smaller text", "reduce text", "text smaller"]):
        directives.append("- DECREASE TEXT SIZE: Make text overlay smaller and more subtle")

    # Background
    if "background" in instruction_lower:
        colors = ["red", "blue", "green", "yellow", "black", "white", "dark", "bright", "purple", "orange", "pink"]
        for color in colors:
            if color in instruction_lower:
                directives.append(f"- BACKGROUND COLOR: Change background to {color} — make it vivid and intentional")
                break
        if "darker" in instruction_lower or "dark background" in instruction_lower:
            directives.append("- BACKGROUND: Significantly darken the background for dramatic effect")
        if "lighter" in instruction_lower or "bright background" in instruction_lower:
            directives.append("- BACKGROUND: Brighten and lighten the background")

    # Contrast
    if any(x in instruction_lower for x in ["more contrast", "higher contrast", "increase contrast", "bolder"]):
        directives.append("- CONTRAST: Increase overall contrast — deeper shadows, brighter highlights, more visual punch")
    if "less contrast" in instruction_lower:
        directives.append("- CONTRAST: Soften contrast for a more muted, calm aesthetic")

    # Face/person
    if any(x in instruction_lower for x in ["add face", "include face", "add person", "show person"]):
        directives.append("- ADD PERSON: Add a person with a highly expressive emotional reaction")
    if any(x in instruction_lower for x in ["remove face", "no face", "remove person", "no person"]):
        directives.append("- REMOVE PERSON: Remove all people and faces from the image")

    # Colors
    if any(x in instruction_lower for x in ["more colorful", "vivid", "saturated", "vibrant"]):
        directives.append("- COLORS: Increase color saturation and vibrancy across the entire image")
    if any(x in instruction_lower for x in ["less colorful", "muted", "desaturate", "monochrome"]):
        directives.append("- COLORS: Desaturate colors to a more muted, calm palette")

    # Text color
    if "text color" in instruction_lower or "change text" in instruction_lower:
        colors = ["red", "blue", "green", "yellow", "black", "white", "purple", "orange", "pink", "gold"]
        for color in colors:
            if color in instruction_lower:
                directives.append(f"- TEXT COLOR: Change text color to {color}")
                break

    # Fallback: pass the instruction as-is if no specific patterns matched
    if not directives:
        directives.append(f"- GENERAL EDIT: {instruction} — apply this change thoughtfully to the design")

    return "\n".join(directives)
