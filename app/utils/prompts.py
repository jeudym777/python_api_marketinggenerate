"""
Prompt templates for AI services.
"""

import random


# OpenAI Prompts
SYSTEM_PROMPT_PHRASES = """You are an expert digital marketing strategist with deep knowledge in advertising copywriting.
Your task is to generate compelling, brief, and effective advertising phrases for marketing campaigns.
Each phrase should be unique, memorable, and suited to different aspects of the marketing strategy.
Phrases should be concise (typically 5-15 words) and address different marketing objectives.
Respect the brand axes and context provided."""

GENERATE_PHRASES_PROMPT = """Generate {num_phrases} unique and compelling advertising phrases for a {company_label} company.

Context Information:
- Manual Text (if provided): {manual_text}
- Brand Axes: {brand_axes}
- Target: Generate varied phrases that address different marketing objectives (awareness, consideration, conversion, retention)

Requirements:
1. Each phrase should be unique and diverse in tone
2. Phrases should be short and impactful (5-15 words)
3. Consider different marketing stages and customer journey
4. Mix emotional, rational, and curiosity-driven approaches
5. Each phrase should include metadata: tone and objective

Return ONLY a valid JSON array with this structure (no additional text):
[
  {{
    "text": "phrase text here",
    "tone": "tone type (emotional/professional/playful/urgent/inspiring)",
    "objective": "marketing objective (awareness/consideration/conversion/retention)"
  }},
  ...
]

Remember: Return ONLY the JSON array, nothing else."""


# Freepik Prompts
SYSTEM_PROMPT_IMAGE = """You are an expert in creating visual prompts for AI image generation.
Transform advertising phrases and product descriptions into detailed, professional image generation prompts.
Your prompts should be rich in visual details, style instructions, and composition guidance."""

GENERATE_IMAGE_PROMPT_TEMPLATE = """Transform this advertising phrase into a detailed visual prompt for AI image generation:

Phrase: "{phrase}"
Style Instructions (optional): {style_instructions}

Creative Direction: {creative_direction}

Create a professional, detailed image prompt that:
1. Describes the visual composition clearly
2. Includes relevant aesthetic and style elements
3. Maintains brand consistency and professional quality
4. Is suitable for commercial/advertising use
5. Is around 80-120 words
6. Does NOT include any text or letters in the image description

Return ONLY the image generation prompt, nothing else."""


# Variation elements to randomize prompts
CREATIVE_DIRECTIONS = [
    "Use a dramatic perspective with bold lighting and strong contrast",
    "Focus on minimalist composition with elegant negative space",
    "Create a warm, inviting atmosphere with soft natural lighting",
    "Use dynamic angles and vibrant energy that conveys motion",
    "Emphasize luxury and premium quality with rich textures",
    "Use a top-down or bird's eye view with organized elements",
    "Create depth with layered elements and atmospheric perspective",
    "Use close-up macro style focusing on key details",
    "Create a wide cinematic shot with environmental storytelling",
    "Use symmetrical composition with balanced geometric elements",
    "Focus on human connection and authentic emotional moments",
    "Use futuristic/modern aesthetic with clean lines and technology",
    "Create a cozy, handcrafted feel with organic textures",
    "Use dramatic silhouettes and backlighting for impact",
    "Focus on color harmony with a specific curated palette",
]

COLOR_PALETTES = [
    "warm golden tones and earth colors",
    "cool blues and silvers with crisp whites",
    "vibrant complementary colors (orange and teal)",
    "monochromatic scheme with rich depth",
    "pastel tones with soft gradients",
    "bold primary colors with high saturation",
    "muted vintage tones with subtle warmth",
    "neon accents against dark backgrounds",
    "natural greens and organic earth tones",
    "sunset palette with warm pinks and purples",
]


REGENERATION_PROMPT_TEMPLATE = """Create a COMPLETELY DIFFERENT visual prompt for this advertising phrase. 
This is a REGENERATION - the previous image was not satisfactory.

Phrase: "{phrase}"
Business Context: {client_context}

{rejection_context}

IMPORTANT REQUIREMENTS:
1. Generate a COMPLETELY NEW visual concept - do NOT repeat the previous approach
2. Use a different composition, angle, and visual metaphor
3. Creative direction: {creative_direction}
4. Color approach: {color_palette}
5. The image must feel unique and freshly generated
6. Professional advertising quality
7. Do NOT include any text or letters in the image
8. Around 80-120 words

Return ONLY the image generation prompt, nothing else."""


def get_system_prompt_phrases() -> str:
    """Get system prompt for phrase generation."""
    return SYSTEM_PROMPT_PHRASES


def get_generate_phrases_prompt(
    num_phrases: int, company_label: str, manual_text: str = None, brand_axes: list = None
) -> str:
    """
    Get formatted prompt for generating advertising phrases.

    Args:
        num_phrases: Number of phrases to generate
        company_label: Company name or sector
        manual_text: Optional manual text from client
        brand_axes: Optional list of brand axes

    Returns:
        Formatted prompt string
    """
    brand_axes_str = ", ".join(brand_axes) if brand_axes else "Not specified"
    manual_text_str = manual_text if manual_text else "Not provided"

    return GENERATE_PHRASES_PROMPT.format(
        num_phrases=num_phrases,
        company_label=company_label,
        manual_text=manual_text_str,
        brand_axes=brand_axes_str,
    )


def get_system_prompt_image() -> str:
    """Get system prompt for image prompt generation."""
    return SYSTEM_PROMPT_IMAGE


def get_image_generation_prompt(
    phrase: str, style_instructions: str = None, aspect_ratio: str = "square_1_1"
) -> str:
    """
    Get formatted prompt for generating image generation instructions.
    Includes random creative direction for variety.

    Args:
        phrase: Advertising phrase to convert to visual prompt
        style_instructions: Optional style instructions
        aspect_ratio: Image aspect ratio

    Returns:
        Formatted image generation prompt
    """
    style_str = (
        style_instructions
        if style_instructions
        else "modern, clean, professional, advertising style"
    )

    creative_direction = random.choice(CREATIVE_DIRECTIONS)

    return GENERATE_IMAGE_PROMPT_TEMPLATE.format(
        phrase=phrase,
        style_instructions=style_str,
        creative_direction=creative_direction,
    )


def get_regeneration_prompt(
    phrase: str,
    client_context: str = "",
    rejection_reasons: list = None,
) -> str:
    """
    Get formatted prompt for regenerating an image with a completely different visual concept.

    Args:
        phrase: Original advertising phrase
        client_context: Business context
        rejection_reasons: Reasons the previous image was rejected

    Returns:
        Formatted regeneration prompt
    """
    rejection_context = ""
    if rejection_reasons:
        reasons_text = "\n- ".join(rejection_reasons)
        rejection_context = f"Previous image was rejected for:\n- {reasons_text}\nAvoid these issues completely."

    creative_direction = random.choice(CREATIVE_DIRECTIONS)
    color_palette = random.choice(COLOR_PALETTES)

    return REGENERATION_PROMPT_TEMPLATE.format(
        phrase=phrase,
        client_context=client_context or "Professional advertising",
        rejection_context=rejection_context,
        creative_direction=creative_direction,
        color_palette=color_palette,
    )
