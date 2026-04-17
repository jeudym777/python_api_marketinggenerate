"""
Generation batch endpoints.
"""

from fastapi import APIRouter, HTTPException, status
import httpx
from app.schemas import (
    GenerationRequest,
    BaseResponse,
    ErrorResponse,
)
from app.services.generation_service import GenerationService
from app.services.freepik_service import FreepikService
from app.services.openai_service import OpenAIService
from app.config import settings
from app.utils.logger import logger
from app.utils.helpers import generate_id

router = APIRouter(prefix="/api/v1", tags=["generation"])


@router.post("/batch/generate", response_model=BaseResponse)
async def generate_batch(request: GenerationRequest) -> BaseResponse:
    """
    Generate a batch of advertising phrases and images.

    Args:
        request: GenerationRequest with company_label, num_phrases, and optional parameters

    Returns:
        BaseResponse: Job ID and generated data

    Raises:
        HTTPException: If generation fails
    """
    try:
        logger.info(
            f"Batch generation requested for: {request.company_label}"
        )

        # Initialize generation service
        generation_service = GenerationService()

        # Execute generation
        result = await generation_service.generate_batch(
            company_label=request.company_label,
            num_phrases=request.num_phrases,
            manual_text=request.manual_text,
            brand_axes=request.brand_axes,
            image_options=request.image_options,
        )

        logger.info(
            f"Batch generation successful: {result.get('job_id')}"
        )

        return BaseResponse(
            success=True,
            message="Batch generado correctamente",
            data=result.get("data"),
        )

    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Batch generation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error durante la generación del batch",
        )


@router.get("/test-simple",response_model=BaseResponse)
async def test_simple() -> BaseResponse:
    return BaseResponse(success=True, message="TEST OK", data={"test": "working"})


@router.get("/image/random-freepik", response_model=BaseResponse)
async def get_random_freepik_image() -> BaseResponse:
    """
    Generate a random AI image:
    1. OpenAI creates a unique creative prompt
    2. Freepik AI text-to-image generates the image
    """
    try:
        import random
        logger.info("🎲 Random AI image generation started")

        # Random creative themes for variety
        themes = [
            "a futuristic cityscape at sunset with neon lights",
            "a serene mountain landscape with a crystal lake",
            "an abstract representation of artificial intelligence",
            "a cozy coffee shop interior with warm lighting",
            "a vibrant street market with colorful stalls",
            "a majestic ocean wave crashing on rocks at golden hour",
            "a minimalist workspace with modern technology",
            "a magical forest with bioluminescent plants",
            "a retro-futuristic space station orbiting Earth",
            "an aerial view of a tropical island paradise",
            "a dramatic thunderstorm over a vast wheat field",
            "a Japanese zen garden in autumn with falling leaves",
            "an underwater coral reef teeming with life",
            "a vintage car on a desert highway at dusk",
            "a bustling cyberpunk marketplace at night",
        ]

        theme = random.choice(themes)

        # Step 1: Use OpenAI to create a detailed, unique image prompt
        openai_service = OpenAIService()
        visual_prompt = openai_service.generate_image_prompt(
            phrase=theme,
            style_instructions="cinematic, high quality, detailed, professional photography",
        )

        logger.info(f"OpenAI generated prompt: {visual_prompt[:100]}...")

        # Step 2: Generate image with Freepik AI
        freepik_service = FreepikService()
        image_id = generate_id()

        # Pick a random Freepik style for extra variety
        styles = ["photo", "digital-art", "3d", "painting", "cartoon"]
        style = random.choice(styles)

        image_result = await freepik_service.generate_image(
            prompt=visual_prompt,
            job_id="random",
            image_id=image_id,
            style=style,
        )
        await freepik_service.close()

        if image_result["success"]:
            return BaseResponse(
                success=True,
                message="✅ Imagen generada con IA",
                data={
                    "image_url": image_result.get("image_url", ""),
                    "external_id": image_result.get("external_id", ""),
                    "prompt": visual_prompt,
                    "theme": theme,
                    "style": style,
                    "provider": "freepik-ai",
                }
            )
        else:
            error_msg = image_result.get("error", "Unknown error")
            logger.error(f"Freepik generation failed: {error_msg}")
            return BaseResponse(
                success=False,
                message=f"❌ Error generando imagen: {error_msg}",
                data=None,
            )

    except Exception as e:
        logger.error(f"Error in random AI image generation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
