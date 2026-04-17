"""
Common schemas shared across the application.
"""

from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


class BaseResponse(BaseModel):
    """
    Base response model for all API responses.
    """

    success: bool = Field(
        ..., description="Indicates if the operation was successful"
    )
    message: str = Field(..., description="Response message")
    data: Optional[Any] = Field(default=None, description="Response data")


class ErrorResponse(BaseModel):
    """
    Error response model.
    """

    success: bool = Field(default=False, description="Always False for errors")
    message: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(default=None, description="Error code")
    details: Optional[str] = Field(default=None, description="Error details")


class HealthResponse(BaseModel):
    """
    Health check response model.
    """

    status: str = Field(..., description="API status")
    timestamp: datetime = Field(..., description="Response timestamp")
    version: str = Field(..., description="API version")


class PaginationParams(BaseModel):
    """
    Pagination parameters for list endpoints.
    """

    skip: int = Field(default=0, ge=0, description="Number of records to skip")
    limit: int = Field(default=10, ge=1, le=100, description="Number of records to return")


class ImageOptions(BaseModel):
    """
    Image generation options.
    """

    aspect_ratio: str = Field(
        default="square_1_1",
        description="Aspect ratio for the image (e.g., 'square_1_1', 'landscape_16_9')",
    )
    style_instructions: Optional[str] = Field(
        default=None,
        description="Style instructions for image generation (e.g., 'realistic, clean, advertising')",
    )
