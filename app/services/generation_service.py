"""
Main generation service orchestrating the complete workflow.
"""

from typing import Dict, List, Optional, Any
import asyncio
from datetime import datetime
from app.services.openai_service import OpenAIService
from app.services.freepik_service import FreepikService
from app.services.storage_service import StorageService
from app.utils.logger import logger
from app.utils.helpers import generate_id, create_job_directory, get_timestamp


class GenerationService:
    """
    Main orchestration service for the complete generation workflow.
    Coordinates OpenAI, Freepik, and Storage services.
    """

    def __init__(self):
        """Initialize generation service with dependent services."""
        self.openai_service = OpenAIService()
        self.freepik_service = FreepikService()
        self.storage_service = StorageService()

    async def generate_batch(
        self,
        company_label: str,
        num_phrases: int,
        manual_text: Optional[str] = None,
        brand_axes: Optional[List[str]] = None,
        image_options: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """
        Generate a complete batch of phrases and images.

        Args:
            company_label: Company name or business sector
            num_phrases: Number of phrases to generate
            manual_text: Optional client text
            brand_axes: Optional brand identity axes
            image_options: Image generation options

        Returns:
            dict: Complete generation response with phrases, images, and metadata
        """
        job_id = generate_id()
        logger.info(f"Starting batch generation job: {job_id}")

        try:
            # 1. Create job storage
            job_dir = self.storage_service.create_job_storage(job_id)
            logger.info(f"Job storage created: {job_dir}")

            # 2. Generate phrases with OpenAI
            phrases_data = self.openai_service.generate_ad_phrases(
                company_label=company_label,
                manual_text=manual_text,
                brand_axes=brand_axes,
                num_phrases=num_phrases,
            )

            # 3. Enrich phrases with IDs
            phrases = []
            for phrase_data in phrases_data:
                phrase_data["phrase_id"] = generate_id()
                phrase_data["status"] = "generated"
                phrases.append(phrase_data)

            # Save phrases to storage
            self.storage_service.save_phrases_data(job_id, phrases)

            # 4. Generate images for each phrase
            images = []
            aspect_ratio = "square_1_1"
            style_instructions = None

            if image_options:
                aspect_ratio = image_options.get(
                    "aspect_ratio", "square_1_1"
                )
                style_instructions = image_options.get(
                    "style_instructions"
                )

            for phrase_item in phrases:
                try:
                    # Generate visual prompt from phrase
                    visual_prompt = (
                        self.openai_service.generate_image_prompt(
                            phrase=phrase_item["text"],
                            style_instructions=style_instructions,
                        )
                    )

                    logger.info(
                        f"Generated visual prompt for phrase: "
                        f"{phrase_item['phrase_id']}"
                    )

                    # Pre-generate image_id so Freepik can save the file
                    image_id = generate_id()

                    # Generate image from visual prompt
                    image_result = await self.freepik_service.generate_image(
                        prompt=visual_prompt,
                        job_id=job_id,
                        image_id=image_id,
                        aspect_ratio=aspect_ratio,
                    )

                    if image_result["success"]:
                        image_data = {
                            "image_id": image_id,
                            "phrase_id": phrase_item["phrase_id"],
                            "prompt_used": visual_prompt,
                            "provider": "freepik",
                            "image_url": image_result.get("image_url"),
                            "external_id": image_result.get("external_id"),
                            "local_path": None,  # For future local storage
                            "status": "generated",
                        }

                        images.append(image_data)
                        logger.info(
                            f"Image generated for phrase: "
                            f"{phrase_item['phrase_id']}"
                        )
                    else:
                        logger.warning(
                            f"Failed to generate image for phrase: "
                            f"{phrase_item['phrase_id']}"
                        )

                except Exception as e:
                    logger.error(
                        f"Error generating image for phrase "
                        f"{phrase_item['phrase_id']}: {str(e)}"
                    )
                    # Continue with next phrase on error
                    continue

            # Save images to storage
            self.storage_service.save_images_data(job_id, images)

            # 5. Create and save complete job metadata
            job_metadata = {
                "job_id": job_id,
                "status": "completed",
                "company_label": company_label,
                "manual_text": manual_text,
                "brand_axes": brand_axes,
                "num_phrases": num_phrases,
                "total_phrases": len(phrases),
                "total_images": len(images),
                "created_at": get_timestamp(),
                "completed_at": get_timestamp(),
                "input": {
                    "company_label": company_label,
                    "manual_text": manual_text,
                    "brand_axes": brand_axes,
                    "num_phrases": num_phrases,
                },
            }

            self.storage_service.save_job_metadata(job_id, job_metadata)

            # 6. Build response
            response = {
                "success": True,
                "message": "Batch generado correctamente",
                "job_id": job_id,
                "data": {
                    "input": job_metadata["input"],
                    "phrases": phrases,
                    "images": images,
                    "summary": {
                        "total_phrases": len(phrases),
                        "total_images": len(images),
                        "status": "completed",
                    },
                },
            }

            logger.info(
                f"Batch generation completed successfully: {job_id}"
            )
            return response

        except Exception as e:
            logger.error(f"Batch generation failed: {str(e)}")
            raise

    async def generate_single_image(
        self,
        phrase: str,
        phrase_id: str,
        job_id: str,
        visual_prompt: str,
    ) -> Dict[str, Any]:
        """
        Generate a single image for regeneration.

        Args:
            phrase: Original phrase text
            phrase_id: ID of the phrase
            job_id: ID of the job
            visual_prompt: Visual prompt for image generation

        Returns:
            dict: Image data with image_id, image_url, etc.
        """
        try:
            logger.info(f"Generating single image for phrase: {phrase_id}")

            image_id = generate_id()

            # Generate image using Freepik
            image_result = await self.freepik_service.generate_image(
                prompt=visual_prompt,
                job_id=job_id,
                image_id=image_id,
            )

            if not image_result["success"]:
                raise Exception("Image generation failed")

            image_data = {
                "image_id": image_id,
                "phrase_id": phrase_id,
                "prompt_used": visual_prompt,
                "provider": "freepik",
                "image_url": image_result.get("image_url"),
                "external_id": image_result.get("external_id"),
                "local_path": None,
                "status": "regenerated",
            }

            logger.info(f"Single image generated: {image_data['image_id']}")
            return image_data

        except Exception as e:
            logger.error(f"Error generating single image: {str(e)}")
            raise

    async def close(self):
        """Clean up resources."""
        await self.freepik_service.close()
