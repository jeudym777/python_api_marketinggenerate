"""
Freepik service for generating images via Freepik AI text-to-image API.
"""

import base64
import os
from typing import Dict, Optional
import httpx
from app.config import settings
from app.utils.logger import logger


# Available Freepik styling options
FREEPIK_STYLES = [
    "photo", "cartoon", "3d", "cyberpunk", "studio-shot",
    "painting", "comic", "pixel-art", "anime", "sketch",
    "digital-art", "origami",
]


class FreepikService:
    """Service for interacting with Freepik AI text-to-image API."""

    def __init__(self):
        """Initialize Freepik service with API key and base URL."""
        self.api_key = settings.freepik_api_key
        self.api_url = settings.freepik_api_url
        self.client = httpx.AsyncClient(timeout=120.0)

    async def generate_image(
        self,
        prompt: str,
        job_id: str = "",
        image_id: str = "",
        aspect_ratio: str = "square_1_1",
        style: str = "photo",
    ) -> Dict:
        """
        Generate an image using Freepik AI text-to-image API.

        Args:
            prompt: Text prompt for image generation
            job_id: Job ID for file storage path
            image_id: Image ID for filename
            aspect_ratio: Image aspect ratio (default: 'square_1_1')
            style: Freepik style (photo, cartoon, 3d, digital-art, etc.)

        Returns:
            Dictionary with success, provider, image_url, base64_data, etc.
        """
        try:
            logger.info(f"Generating image with Freepik. Style: {style}")
            logger.info(f"Prompt (first 200 chars): {prompt[:200]}")

            headers = {
                "x-freepik-api-key": self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            }

            # Freepik AI text-to-image payload
            payload = {
                "prompt": prompt,
                "styling": {
                    "style": style if style in FREEPIK_STYLES else "photo",
                },
            }

            # Freepik text-to-image endpoint
            endpoint = f"{self.api_url}ai/text-to-image"
            logger.info(f"Calling Freepik API: {endpoint}")

            response = await self.client.post(
                endpoint,
                json=payload,
                headers=headers,
            )

            response.raise_for_status()
            response_data = response.json()

            # Extract base64 image from response
            data_list = response_data.get("data", [])
            if not data_list or "base64" not in data_list[0]:
                logger.error(f"Unexpected Freepik response format: {list(response_data.keys())}")
                return {
                    "success": False,
                    "provider": "freepik",
                    "error": "No image data in Freepik response",
                }

            base64_data = data_list[0]["base64"]

            # Save image to disk if job_id and image_id provided
            image_url = ""
            if job_id and image_id:
                image_url = self._save_base64_image(job_id, image_id, base64_data)
            else:
                # Return as data URL for direct display
                image_url = f"data:image/jpeg;base64,{base64_data}"

            logger.info("Image generated successfully from Freepik")

            return {
                "success": True,
                "provider": "freepik",
                "external_id": response_data.get("id", ""),
                "image_url": image_url,
                "base64_data": base64_data,
                "raw_response": {k: v for k, v in response_data.items() if k != "data"},
            }

        except httpx.HTTPStatusError as e:
            error_body = ""
            try:
                error_body = e.response.text
            except Exception:
                pass
            logger.error(
                f"Freepik API HTTP error: {e.response.status_code} - {error_body}"
            )
            return {
                "success": False,
                "provider": "freepik",
                "error": f"HTTP {e.response.status_code}: {error_body}",
                "status_code": e.response.status_code,
            }
        except Exception as e:
            logger.error(f"Unexpected error in generate_image: {str(e)}")
            return {
                "success": False,
                "provider": "freepik",
                "error": str(e),
            }

    def _save_base64_image(self, job_id: str, image_id: str, base64_data: str) -> str:
        """Save base64 image data to disk and return the relative URL path."""
        images_dir = os.path.join(settings.storage_dir, "jobs", job_id, "images")
        os.makedirs(images_dir, exist_ok=True)

        filename = f"{image_id}.jpg"
        filepath = os.path.join(images_dir, filename)

        image_bytes = base64.b64decode(base64_data)
        with open(filepath, "wb") as f:
            f.write(image_bytes)

        # Return relative path that can be served by StaticFiles
        relative_url = f"storage/jobs/{job_id}/images/{filename}"
        logger.info(f"Image saved: {relative_url}")
        return relative_url

    async def search_images(
        self,
        query: str,
        count: int = 1
    ) -> Dict:
        """
        Search for images using Freepik API.

        Args:
            query: Search query
            count: Number of images to return

        Returns:
            Dictionary containing search results

        Raises:
            Exception: If API call fails
        """
        try:
            logger.info(f"Searching Freepik images for query: {query}")

            headers = {
                "X-Freepik-API-Key": self.api_key,
                "Content-Type": "application/json",
            }

            params = {
                "query": query,
                "count": count
            }

            response = await self.client.get(
                f"{self.api_url}resources",
                params=params,
                headers=headers,
            )

            response.raise_for_status()
            response_data = response.json()

            logger.info(f"Search successful, found {len(response_data.get('data', []))} images")

            # Extract first image
            if response_data.get("data") and len(response_data["data"]) > 0:
                image = response_data["data"][0]
                return {
                    "success": True,
                    "provider": "freepik",
                    "external_id": image.get("id", ""),
                    "image_url": image.get("url", ""),
                    "title": image.get("title", query),
                    "raw_response": response_data,
                }
            else:
                return {
                    "success": False,
                    "provider": "freepik",
                    "error": "No images found",
                }

        except httpx.HTTPStatusError as e:
            logger.error(
                f"Freepik API HTTP error during search: {e.response.status_code}"
            )
            return {
                "success": False,
                "provider": "freepik",
                "error": f"HTTP {e.response.status_code}: {str(e)}",
                "status_code": e.response.status_code,
            }
        except Exception as e:
            logger.error(f"Unexpected error in search_images: {str(e)}")
            return {
                "success": False,
                "provider": "freepik",
                "error": str(e),
            }

    def _map_aspect_ratio_to_size(self, aspect_ratio: str) -> str:
        """
        Map aspect ratio to Freepik API size format.

        Args:
            aspect_ratio: Aspect ratio string

        Returns:
            Size format compatible with Freepik API
        """
        mapping = {
            "square_1_1": "1024x1024",
            "landscape_16_9": "1536x864",
            "portrait_9_16": "864x1536",
            "landscape_4_3": "1024x768",
            "portrait_3_4": "768x1024",
        }
        return mapping.get(aspect_ratio, "1024x1024")

    async def close(self):
        """Close HTTP client connection."""
        await self.client.aclose()

    def __del__(self):
        """Ensure client is closed on deletion."""
        try:
            # Note: In async context, this might not work properly
            # Consider using context managers or explicit close() calls
            pass
        except Exception as e:
            logger.warning(f"Error during FreepikService cleanup: {str(e)}")

