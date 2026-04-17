"""
Health check endpoints.
"""

from fastapi import APIRouter
from datetime import datetime
from app.schemas import HealthResponse
from app.utils.logger import logger

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns:
        HealthResponse: Application status and timestamp
    """
    logger.info("Health check requested")
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0",
    )


@router.get("/test-endpoint-xyz")
async def test_new_endpoint():
    """Test endpoint."""
    return {"test": "endpoint working", "message": "If you see this, updates are working!"}
