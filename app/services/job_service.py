"""
Job service for managing job metadata and queries.
"""

from typing import Dict, Optional, List, Any
from app.services.storage_service import StorageService
from app.utils.logger import logger


class JobService:
    """Service for managing job data and queries."""

    def __init__(self):
        """Initialize job service with storage service."""
        self.storage = StorageService()

    def get_job_by_id(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve job metadata by ID.

        Args:
            job_id: Unique job identifier

        Returns:
            dict: Job metadata or None if not found
        """
        try:
            logger.info(f"Retrieving job: {job_id}")
            metadata = self.storage.load_job_metadata(job_id)

            if not metadata:
                logger.warning(f"Job not found: {job_id}")
                return None

            return metadata

        except Exception as e:
            logger.error(f"Error retrieving job: {str(e)}")
            raise

    def list_all_jobs(self) -> List[Dict[str, Any]]:
        """
        List all jobs with their metadata.

        Returns:
            list: List of job metadata dictionaries
        """
        try:
            job_ids = self.storage.list_jobs()
            jobs = []

            for job_id in job_ids:
                metadata = self.storage.load_job_metadata(job_id)
                if metadata:
                    jobs.append(metadata)

            logger.info(f"Retrieved {len(jobs)} jobs")
            return jobs

        except Exception as e:
            logger.error(f"Error listing jobs: {str(e)}")
            raise

    def get_job_summary(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get summary statistics for a job.

        Args:
            job_id: Unique job identifier

        Returns:
            dict: Job summary or None if not found
        """
        try:
            metadata = self.get_job_by_id(job_id)

            if not metadata:
                return None

            summary = {
                "job_id": job_id,
                "status": metadata.get("status", "unknown"),
                "total_phrases": metadata.get("total_phrases", 0),
                "total_images": metadata.get("total_images", 0),
                "created_at": metadata.get("created_at"),
                "completed_at": metadata.get("completed_at"),
                "company_label": metadata.get("company_label"),
            }

            return summary

        except Exception as e:
            logger.error(f"Error getting job summary: {str(e)}")
            raise

    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get overall storage statistics.

        Returns:
            dict: Storage statistics
        """
        return self.storage.get_storage_stats()
