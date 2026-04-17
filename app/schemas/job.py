"""
Job-related schemas.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class JobMetadata(BaseModel):
    """
    Complete job metadata.
    """

    job_id: str = Field(..., description="Unique job identifier")
    company_label: str = Field(..., description="Company label from request")
    manual_text: Optional[str] = Field(default=None, description="Manual text from request")
    brand_axes: Optional[List[str]] = Field(default=None, description="Brand axes from request")
    num_phrases: int = Field(..., description="Number of phrases requested")
    status: str = Field(..., description="Job status (pending, completed, failed)")
    created_at: datetime = Field(..., description="Job creation timestamp")
    completed_at: Optional[datetime] = Field(default=None, description="Job completion timestamp")
    total_phrases: int = Field(..., description="Total phrases in this job")
    total_images: int = Field(..., description="Total images in this job")


class JobResponse(BaseModel):
    """
    Response model for job retrieval.
    """

    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    data: Optional[JobMetadata] = Field(default=None, description="Job metadata")


class JobListResponse(BaseModel):
    """
    Response model for job list retrieval.
    """

    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    total: int = Field(..., description="Total number of jobs")
    jobs: List[JobMetadata] = Field(..., description="List of jobs")
