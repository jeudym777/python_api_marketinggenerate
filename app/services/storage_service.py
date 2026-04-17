"""
Storage service for managing local file storage and metadata.
"""

import os
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
from app.config import settings
from app.utils.logger import logger
from app.utils.helpers import (
    create_job_directory,
    get_image_storage_path,
    generate_id,
)


class StorageService:
    """Service for managing job and image storage."""

    def __init__(self):
        """Initialize storage service."""
        self.storage_dir = settings.storage_dir
        self._ensure_storage_initialized()

    def _ensure_storage_initialized(self) -> None:
        """Ensure all storage directories exist."""
        try:
            os.makedirs(self.storage_dir, exist_ok=True)
            os.makedirs(os.path.join(self.storage_dir, "jobs"), exist_ok=True)
            logger.info("Storage directories initialized")
        except Exception as e:
            logger.error(f"Failed to initialize storage: {str(e)}")
            raise

    def create_job_storage(self, job_id: str) -> str:
        """
        Create storage directories for a job.

        Args:
            job_id: Unique job identifier

        Returns:
            str: Path to job storage directory
        """
        try:
            job_path = create_job_directory(job_id)
            logger.info(f"Created job storage: {job_path}")
            return job_path
        except Exception as e:
            logger.error(f"Failed to create job storage: {str(e)}")
            raise

    def save_job_metadata(self, job_id: str, metadata: Dict[str, Any]) -> str:
        """
        Save complete job metadata to JSON file.

        Args:
            job_id: Unique job identifier
            metadata: Job metadata dictionary

        Returns:
            str: Path to saved metadata file
        """
        try:
            job_dir = os.path.join(
                self.storage_dir, "jobs", job_id, "metadata"
            )
            os.makedirs(job_dir, exist_ok=True)

            metadata_file = os.path.join(job_dir, "job_metadata.json")

            with open(metadata_file, "w", encoding="utf-8") as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False,
                         default=str)

            logger.info(f"Job metadata saved: {metadata_file}")
            return metadata_file

        except Exception as e:
            logger.error(f"Failed to save job metadata: {str(e)}")
            raise

    def load_job_metadata(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Load job metadata from JSON file.

        Args:
            job_id: Unique job identifier

        Returns:
            dict: Job metadata or None if not found
        """
        try:
            metadata_file = os.path.join(
                self.storage_dir, "jobs", job_id, "metadata", "job_metadata.json"
            )

            if not os.path.exists(metadata_file):
                logger.warning(f"Metadata file not found: {metadata_file}")
                return None

            with open(metadata_file, "r", encoding="utf-8") as f:
                metadata = json.load(f)

            logger.info(f"Job metadata loaded: {job_id}")
            return metadata

        except Exception as e:
            logger.error(f"Failed to load job metadata: {str(e)}")
            return None

    def save_phrases_data(
        self, job_id: str, phrases: List[Dict[str, Any]]
    ) -> str:
        """
        Save generated phrases to JSON file.

        Args:
            job_id: Unique job identifier
            phrases: List of phrase dictionaries

        Returns:
            str: Path to saved phrases file
        """
        try:
            job_dir = os.path.join(
                self.storage_dir, "jobs", job_id, "metadata"
            )
            os.makedirs(job_dir, exist_ok=True)

            phrases_file = os.path.join(job_dir, "phrases.json")

            with open(phrases_file, "w", encoding="utf-8") as f:
                json.dump(phrases, f, indent=2, ensure_ascii=False)

            logger.info(f"Phrases data saved: {phrases_file}")
            return phrases_file

        except Exception as e:
            logger.error(f"Failed to save phrases data: {str(e)}")
            raise

    def save_images_data(
        self, job_id: str, images: List[Dict[str, Any]]
    ) -> str:
        """
        Save generated images metadata to JSON file.

        Args:
            job_id: Unique job identifier
            images: List of image metadata dictionaries

        Returns:
            str: Path to saved images file
        """
        try:
            job_dir = os.path.join(
                self.storage_dir, "jobs", job_id, "metadata"
            )
            os.makedirs(job_dir, exist_ok=True)

            images_file = os.path.join(job_dir, "images.json")

            with open(images_file, "w", encoding="utf-8") as f:
                json.dump(images, f, indent=2, ensure_ascii=False)

            logger.info(f"Images data saved: {images_file}")
            return images_file

        except Exception as e:
            logger.error(f"Failed to save images data: {str(e)}")
            raise

    def get_job_images_path(self, job_id: str) -> str:
        """
        Get the path for storing job images.

        Args:
            job_id: Unique job identifier

        Returns:
            str: Path to images directory
        """
        images_path = os.path.join(
            self.storage_dir, "jobs", job_id, "images"
        )
        os.makedirs(images_path, exist_ok=True)
        return images_path

    def save_image_reference(
        self, job_id: str, image_id: str, image_data: Dict[str, Any]
    ) -> str:
        """
        Save individual image reference metadata.

        Args:
            job_id: Unique job identifier
            image_id: Unique image identifier
            image_data: Image metadata

        Returns:
            str: Path to saved image reference file
        """
        try:
            images_dir = self.get_job_images_path(job_id)
            image_file = os.path.join(images_dir, f"{image_id}.json")

            with open(image_file, "w", encoding="utf-8") as f:
                json.dump(image_data, f, indent=2, ensure_ascii=False,
                         default=str)

            logger.info(f"Image reference saved: {image_file}")
            return image_file

        except Exception as e:
            logger.error(f"Failed to save image reference: {str(e)}")
            raise

    def list_jobs(self) -> List[str]:
        """
        List all job IDs in storage.

        Returns:
            list: List of job IDs
        """
        try:
            jobs_dir = os.path.join(self.storage_dir, "jobs")
            if not os.path.exists(jobs_dir):
                return []

            job_ids = [
                d for d in os.listdir(jobs_dir)
                if os.path.isdir(os.path.join(jobs_dir, d))
            ]
            logger.info(f"Found {len(job_ids)} jobs in storage")
            return job_ids

        except Exception as e:
            logger.error(f"Failed to list jobs: {str(e)}")
            return []

    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics.

        Returns:
            dict: Storage statistics
        """
        try:
            jobs_list = self.list_jobs()
            total_jobs = len(jobs_list)

            total_size = 0
            for root, dirs, files in os.walk(self.storage_dir):
                for file in files:
                    total_size += os.path.getsize(
                        os.path.join(root, file)
                    )

            return {
                "total_jobs": total_jobs,
                "storage_size_bytes": total_size,
                "storage_size_mb": round(total_size / (1024 * 1024), 2),
                "jobs": jobs_list,
            }

        except Exception as e:
            logger.error(f"Failed to get storage stats: {str(e)}")
            return {"error": str(e)}
