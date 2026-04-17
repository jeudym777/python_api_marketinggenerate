"""
Image regeneration endpoints.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from app.services.generation_service import GenerationService
from app.services.openai_service import OpenAIService
from app.utils.logger import logger
from app.utils.prompts import get_regeneration_prompt

router = APIRouter(prefix="/api/v1", tags=["regeneration"])


class RegenerationRequest(BaseModel):
    """Request model for image regeneration."""
    job_id: str
    phrase_id: str
    image_id: str
    phrase_text: str
    client_context: str
    rejection_reasons: Optional[List[str]] = None


class ImageData(BaseModel):
    """Image data structure."""
    image_id: str
    phrase_id: str
    prompt_used: str
    image_url: str
    status: str


class RegenerationResponse(BaseModel):
    """Response model for regeneration."""
    success: bool
    image: ImageData


@router.post("/images/regenerate", response_model=RegenerationResponse)
async def regenerate_image(request: RegenerationRequest) -> RegenerationResponse:
    """
    Regenerate an image for a phrase based on rejection reasons.
    Uses OpenAI to create a completely different visual prompt each time.
    """
    try:
        logger.info(
            f"Image regeneration requested for phrase {request.phrase_id} "
            f"(job: {request.job_id[:8]}...)"
        )

        generation_service = GenerationService()
        openai_service = OpenAIService()

        # Step 1: Build a regeneration instruction prompt with random variation
        regen_instruction = get_regeneration_prompt(
            phrase=request.phrase_text,
            client_context=request.client_context,
            rejection_reasons=request.rejection_reasons or [],
        )

        # Step 2: Use OpenAI to generate a completely new visual prompt
        visual_prompt = openai_service.generate_image_prompt_from_instruction(
            instruction=regen_instruction,
        )

        logger.info(f"New visual prompt generated: {visual_prompt[:100]}...")

        # Step 3: Generate new image with the varied prompt
        new_image_data = await generation_service.generate_single_image(
            phrase=request.phrase_text,
            phrase_id=request.phrase_id,
            job_id=request.job_id,
            visual_prompt=visual_prompt,
        )

        logger.info(
            f"Image regeneration successful: "
            f"{new_image_data.get('image_id')}"
        )

        return RegenerationResponse(
            success=True,
            image={
                "image_id": new_image_data.get("image_id"),
                "phrase_id": request.phrase_id,
                "prompt_used": visual_prompt,
                "image_url": new_image_data.get("image_url"),
                "status": "regenerated",
            }
        )

    except Exception as e:
        logger.error(f"Image regeneration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al regenerar imagen: {str(e)}",
        )
