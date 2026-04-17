#!/usr/bin/env python3
"""
FastAPI server for Freepik random images - CORS enabled
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import random

app = FastAPI()

# Enable CORS for all routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS", "PUT", "DELETE"],
    allow_headers=["*"],
)

class ImageResponse(BaseModel):
    success: bool
    message: str
    data: dict = None

@app.options("/api/v1/image/random-freepik")
async def options_handler():
    """Handle CORS preflight for image endpoint"""
    return {}

@app.get("/api/v1/image/random-freepik", response_model=ImageResponse)
async def get_random_image():
    """Get random image from Freepik"""
    try:
        prompts = ["sunset", "ocean", "mountain", "forest", "city"]
        prompt = random.choice(prompts)

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://api.freepik.com/v1/resources",
                params={"query": prompt, "count": 1},
                headers={"X-Freepik-API-Key": "FPSX824b96857f352ae015ef799a1ef50837"}
            )

            if resp.status_code == 200:
                data = resp.json()
                if data.get("data"):
                    img = data["data"][0]
                    image_url = img["image"]["source"]["url"]

                    return ImageResponse(
                        success=True,
                        message="Image found",
                        data={
                            "image_url": image_url,
                            "external_id": img.get("id"),
                            "prompt": prompt,
                            "provider": "freepik",
                            "title": img.get("title")
                        }
                    )

        return ImageResponse(success=False, message="No images found")

    except Exception as e:
        return ImageResponse(success=False, message=f"Error: {str(e)}")

@app.get("/health")
async def health():
    return {"status": "ok", "version": "fastapi-v3"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9999, log_level="error")
