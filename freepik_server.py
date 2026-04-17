#!/usr/bin/env python3
"""
Simple Freepik proxy server to avoid CORS issues
"""
import asyncio
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ImageResponse(BaseModel):
    success: bool
    message: str
    data: dict = None

@app.get("/api/v1/image/random-freepik", response_model=ImageResponse)
async def get_random_freepik_image():
    """Get random image from Freepik API."""
    try:
        prompts = ["modern office", "nature landscape", "technology", "city", "business meeting"]
        prompt = random.choice(prompts)

        api_key = "FPSX824b96857f352ae015ef799a1ef50837"

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.get(
                "https://api.freepik.com/v1/resources",
                params={"query": prompt, "count": 1},
                headers={"X-Freepik-API-Key": api_key}
            )

            print(f"Freepik response: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                if data.get("data") and len(data["data"]) > 0:
                    image = data["data"][0]

                    # Extract the actual image URL from the nested structure
                    image_url = ""
                    if image.get("image") and image["image"].get("source"):
                        image_url = image["image"]["source"].get("url", "")
                    if not image_url:
                        image_url = image.get("url", "")

                    return ImageResponse(
                        success=True,
                        message="✅ Imagen encontrada",
                        data={
                            "image_url": image_url,
                            "external_id": image.get("id", ""),
                            "prompt": prompt,
                            "provider": "freepik",
                            "title": image.get("title", prompt)
                        }
                    )

            return ImageResponse(success=False, message="❌ No images found", data=None)

    except Exception as e:
        print(f"Error: {str(e)}")
        return ImageResponse(success=False, message=f"Error: {str(e)}", data=None)

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
