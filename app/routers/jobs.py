"""
Job management endpoints.
"""

from fastapi import APIRouter, HTTPException, status
from typing import Optional
from app.schemas import JobResponse, JobListResponse, BaseResponse
from app.services.job_service import JobService
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1", tags=["jobs"])

job_service = JobService()


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str) -> JobResponse:
    """
    Retrieve complete job metadata by ID.

    Args:
        job_id: Unique job identifier

    Returns:
        JobResponse: Job metadata

    Raises:
        HTTPException: If job not found or error occurs
    """
    try:
        logger.info(f"Job retrieval requested: {job_id}")

        metadata = job_service.get_job_by_id(job_id)

        if not metadata:
            logger.warning(f"Job not found: {job_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job {job_id} not found",
            )

        return JobResponse(
            success=True,
            message="Job recuperado exitosamente",
            data=metadata,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error recuperando el job",
        )


@router.get("/jobs", response_model=JobListResponse)
async def list_jobs(skip: int = 0, limit: int = 10) -> JobListResponse:
    """
    List all jobs with pagination support.

    Args:
        skip: Number of records to skip
        limit: Number of records to return

    Returns:
        JobListResponse: List of jobs

    Raises:
        HTTPException: If error occurs
    """
    try:
        logger.info(f"Job listing requested: skip={skip}, limit={limit}")

        all_jobs = job_service.list_all_jobs()

        # Apply pagination
        paginated_jobs = all_jobs[skip : skip + limit]

        return JobListResponse(
            success=True,
            message="Jobs liados exitosamente",
            total=len(all_jobs),
            jobs=paginated_jobs,
        )

    except Exception as e:
        logger.error(f"Error listing jobs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error listando los jobs",
        )


@router.get("/jobs/{job_id}/summary", response_model=BaseResponse)
async def get_job_summary(job_id: str) -> BaseResponse:
    """
    Get summary statistics for a job.

    Args:
        job_id: Unique job identifier

    Returns:
        BaseResponse: Job summary

    Raises:
        HTTPException: If job not found or error occurs
    """
    try:
        logger.info(f"Job summary requested: {job_id}")

        summary = job_service.get_job_summary(job_id)

        if not summary:
            logger.warning(f"Job not found for summary: {job_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job {job_id} not found",
            )

        return BaseResponse(
            success=True,
            message="Resumen del job obtenido exitosamente",
            data=summary,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error obteniendo el resumen del job",
        )


@router.get("/storage/stats", response_model=BaseResponse)
async def get_storage_stats() -> BaseResponse:
    """
    Get storage statistics.

    Returns:
        BaseResponse: Storage statistics
    """
    try:
        logger.info("Storage stats requested")

        stats = job_service.get_storage_stats()

        return BaseResponse(
            success=True,
            message="Estadísticas de almacenamiento obtenidas",
            data=stats,
        )

    except Exception as e:
        logger.error(f"Error getting storage stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error obteniendo estadísticas de almacenamiento",
        )
