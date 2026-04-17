"""
OpenAI service for generating advertising phrases.
"""

import json
from typing import List, Dict, Optional
from openai import OpenAI, AuthenticationError, APIError
from app.config import settings
from app.utils.logger import logger
from app.utils.prompts import (
    get_system_prompt_phrases,
    get_generate_phrases_prompt,
)
from app.utils.helpers import parse_json_response


class OpenAIService:
    """Service for interacting with OpenAI API."""

    def __init__(self):
        """Initialize OpenAI service with API key from config."""
        self.client = OpenAI(api_key=settings.openai_api_key)

    def generate_ad_phrases(
        self,
        company_label: str,
        manual_text: Optional[str] = None,
        brand_axes: Optional[List[str]] = None,
        num_phrases: int = 5,
    ) -> List[Dict[str, str]]:
        """
        Generate advertising phrases using OpenAI.

        Args:
            company_label: Company name or business sector
            manual_text: Optional manual text provided by client
            brand_axes: Optional list of brand identity axes
            num_phrases: Number of phrases to generate

        Returns:
            List of phrase dictionaries with text, tone, and objective

        Raises:
            ValueError: If API response is invalid
            Exception: If API call fails
        """
        try:
            logger.info(
                f"Generating {num_phrases} phrases for {company_label}"
            )

            # Build the prompt
            user_prompt = get_generate_phrases_prompt(
                num_phrases=num_phrases,
                company_label=company_label,
                manual_text=manual_text,
                brand_axes=brand_axes,
            )

            system_prompt = get_system_prompt_phrases()

            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=settings.openai_temperature,
                max_tokens=2000,
            )

            # Extract response content
            response_text = response.choices[0].message.content.strip()
            logger.debug(f"OpenAI raw response: {response_text}")

            # Parse JSON response
            phrases_data = parse_json_response(response_text)

            # Validate response format
            if not isinstance(phrases_data, list):
                raise ValueError("Expected JSON array response from OpenAI")

            # Validate each phrase
            validated_phrases = []
            for phrase in phrases_data:
                if not all(
                    key in phrase for key in ["text", "tone", "objective"]
                ):
                    logger.warning(
                        f"Phrase missing required fields: {phrase}"
                    )
                    continue
                validated_phrases.append(phrase)

            if len(validated_phrases) == 0:
                raise ValueError("No valid phrases in OpenAI response")

            logger.info(
                f"Successfully generated {len(validated_phrases)} phrases"
            )
            return validated_phrases

        except AuthenticationError:
            logger.error("OpenAI authentication failed - check API key")
            raise Exception(
                "OpenAI authentication failed. Check OPENAI_API_KEY"
            )
        except APIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise Exception(f"OpenAI API error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in generate_ad_phrases: {str(e)}")
            raise

    def generate_image_prompt(
        self, phrase: str, style_instructions: Optional[str] = None
    ) -> str:
        """
        Generate a visual prompt from an advertising phrase using OpenAI.

        Args:
            phrase: Advertising phrase to convert to visual prompt
            style_instructions: Optional style instructions

        Returns:
            Generated visual prompt for image generation

        Raises:
            Exception: If API call fails
        """
        try:
            logger.info(f"Generating visual prompt for phrase: {phrase}")

            from app.utils.prompts import get_image_generation_prompt, get_system_prompt_image

            user_prompt = get_image_generation_prompt(
                phrase=phrase, style_instructions=style_instructions
            )

            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": get_system_prompt_image(),
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    }
                ],
                temperature=0.8,
                max_tokens=500,
            )

            visual_prompt = (
                response.choices[0].message.content.strip()
            )
            logger.info("Visual prompt generated successfully")
            return visual_prompt

        except Exception as e:
            logger.error(f"Error generating visual prompt: {str(e)}")
            raise

    def generate_image_prompt_from_instruction(
        self, instruction: str,
    ) -> str:
        """
        Generate a visual prompt from a detailed instruction (used for regeneration).
        Uses higher temperature for more creative variation.

        Args:
            instruction: Detailed instruction with context, rejection reasons, etc.

        Returns:
            Generated visual prompt for image generation
        """
        try:
            logger.info("Generating varied visual prompt from instruction")

            from app.utils.prompts import get_system_prompt_image

            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": get_system_prompt_image(),
                    },
                    {
                        "role": "user",
                        "content": instruction,
                    }
                ],
                temperature=0.95,  # Higher temperature for more variation
                max_tokens=500,
            )

            visual_prompt = response.choices[0].message.content.strip()
            logger.info(f"Varied visual prompt generated: {visual_prompt[:80]}...")
            return visual_prompt

        except Exception as e:
            logger.error(f"Error generating varied visual prompt: {str(e)}")
            raise
