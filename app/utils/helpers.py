"""
Helper utilities and common functions.
"""

import uuid
import json
import os
from typing import Any, Dict
from datetime import datetime
from app.config import settings
from app.utils.logger import logger


def generate_id() -> str:
    """
    Generate a unique UUID string.

    Returns:
        str: UUID as a string
    """
    return str(uuid.uuid4())


def create_job_directory(job_id: str) -> str:
    """
    Create and return the path for a job's storage directory.

    Args:
        job_id: Unique job identifier

    Returns:
        str: Path to the job's directory
    """
    job_dir = os.path.join(settings.storage_dir, "jobs", job_id)
    os.makedirs(job_dir, exist_ok=True)

    # Create subdirectories
    os.makedirs(os.path.join(job_dir, "images"), exist_ok=True)
    os.makedirs(os.path.join(job_dir, "metadata"), exist_ok=True)

    return job_dir


def save_json_metadata(job_id: str, filename: str, data: Dict[str, Any]) -> str:
    """
    Save metadata as JSON file.

    Args:
        job_id: Unique job identifier
        filename: Filename for the metadata file
        data: Data to save as JSON

    Returns:
        str: Path to the saved file
    """
    job_dir = os.path.join(settings.storage_dir, "jobs", job_id, "metadata")
    file_path = os.path.join(job_dir, f"{filename}.json")

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        logger.info(f"Metadata saved: {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"Error saving metadata: {str(e)}")
        raise


def load_json_metadata(job_id: str, filename: str) -> Dict[str, Any]:
    """
    Load metadata from JSON file.

    Args:
        job_id: Unique job identifier
        filename: Filename for the metadata file

    Returns:
        dict: Loaded metadata
    """
    job_dir = os.path.join(settings.storage_dir, "jobs", job_id, "metadata")
    file_path = os.path.join(job_dir, f"{filename}.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"Metadata file not found: {file_path}")
        return {}
    except Exception as e:
        logger.error(f"Error loading metadata: {str(e)}")
        return {}


def parse_json_response(response_text: str) -> Dict[str, Any]:
    """
    Parse JSON response from AI service, handling potential markdown code blocks.

    Args:
        response_text: Response text that may contain JSON

    Returns:
        dict: Parsed JSON data

    Raises:
        ValueError: If JSON parsing fails
    """
    # Remove markdown code blocks if present
    if response_text.startswith("```"):
        response_text = response_text.split("```")[1]
        if response_text.startswith("json"):
            response_text = response_text[4:]

    response_text = response_text.strip()

    try:
        return json.loads(response_text)
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error: {str(e)}")
        raise ValueError(f"Failed to parse JSON response: {str(e)}")


def get_image_storage_path(job_id: str, image_id: str) -> str:
    """
    Get the storage path for an image relative to storage directory.

    Args:
        job_id: Unique job identifier
        image_id: Unique image identifier

    Returns:
        str: Relative path for the image
    """
    return f"jobs/{job_id}/images/{image_id}"


def ensure_storage_initialized() -> bool:
    """
    Ensure all storage directories are initialized.

    Returns:
        bool: True if initialization was successful
    """
    try:
        os.makedirs(settings.storage_dir, exist_ok=True)
        os.makedirs(os.path.join(settings.storage_dir, "jobs"), exist_ok=True)
        logger.info("Storage directories initialized")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize storage: {str(e)}")
        return False


def get_timestamp() -> str:
    """
    Get current timestamp in ISO format.

    Returns:
        str: ISO formatted timestamp
    """
    return datetime.utcnow().isoformat()
