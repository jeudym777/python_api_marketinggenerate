"""
Generation request and response schemas.
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class GenerationRequest(BaseModel):
    """
    Request model for batch generation.
    """

    company_label: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Company name or business sector",
    )
    manual_text: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional base text provided by the client",
    )
    brand_axes: Optional[List[str]] = Field(
        default=None,
        description="Brand identity axes (e.g., ['emotional', 'close', 'modern'])",
    )
    num_phrases: int = Field(
        default=5, ge=1, le=20, description="Number of phrases to generate"
    )
    image_options: Optional[dict] = Field(
        default=None, description="Image generation options"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "company_label": "Café Premium",
                "manual_text": "Café de especialidad de alta calidad",
                "brand_axes": ["emocional", "cercano", "moderno"],
                "num_phrases": 5,
                "image_options": {
                    "aspect_ratio": "square_1_1",
                    "style_instructions": "realista, limpio, publicitario",
                },
            }
        }


class PhraseData(BaseModel):
    """
    Single phrase data in the response.
    """

    phrase_id: str = Field(..., description="Unique phrase identifier")
    text: str = Field(..., description="Advertising phrase text")
    tone: str = Field(..., description="Tone of the phrase (e.g., 'emotional', 'professional')")
    objective: str = Field(..., description="Marketing objective (e.g., 'awareness', 'conversion')")
    status: str = Field(default="generated", description="Generation status")


class ImageData(BaseModel):
    """
    Single image data in the response.
    """

    image_id: str = Field(..., description="Unique image identifier")
    phrase_id: str = Field(..., description="Associated phrase identifier")
    prompt_used: str = Field(..., description="Prompt used to generate the image")
    provider: str = Field(..., description="Image provider (e.g., 'freepik')")
    image_url: Optional[str] = Field(default=None, description="URL or local path to the image")
    local_path: Optional[str] = Field(
        default=None, description="Local storage path relative to storage directory"
    )
    status: str = Field(default="generated", description="Generation status")


class GenerationSummary(BaseModel):
    """
    Summary of generation job.
    """

    total_phrases: int = Field(..., description="Total phrases generated")
    total_images: int = Field(..., description="Total images generated")
    status: str = Field(..., description="Overall job status")


class GenerationResponse(BaseModel):
    """
    Complete generation response with all data.
    """

    job_id: str = Field(..., description="Unique job identifier")
    input: dict = Field(..., description="Input data for the generation")
    phrases: List[PhraseData] = Field(..., description="Generated phrases")
    images: List[ImageData] = Field(..., description="Generated images")
    summary: GenerationSummary = Field(..., description="Generation summary")
