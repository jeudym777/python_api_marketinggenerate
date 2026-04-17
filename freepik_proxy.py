#!/usr/bin/env python3
"""
Simple Freepik proxy - VERSIÓN 2 - Imagen directa
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import random
import asyncio

app = FastAPI()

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
    try:
        prompts = ["beautiful nature", "modern technology", "city landscape", "office workspace", "business"]
        prompt = random.choice(prompts)
        api_key = "FPSX824b96857f352ae015ef799a1ef50837"

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.get(
                "https://api.freepik.com/v1/resources",
                params={"query": prompt, "count": 1},
                headers={"X-Freepik-API-Key": api_key}
            )

            if resp.status_code == 200:
                data = resp.json()
                if data.get("data") and len(data["data"]) > 0:
                    img = data["data"][0]

                    # Get the direct image URL
                    image_url = ""
                    try:
                        image_url = img["image"]["source"]["url"]
                    except (KeyError, TypeError):
                        image_url = img.get("url", "")

                    return ImageResponse(
                        success=True,
                        message="Found image",
                        data={
                            "image_url": image_url,
                            "external_id": img.get("id", ""),
                            "prompt": prompt,
                            "provider": "freepik",
                            "title": img.get("title", prompt)
                        }
                    )

            return ImageResponse(success=False, message="No images", data=None)

    except Exception as e:
        return ImageResponse(success=False, message=str(e), data=None)

@app.get("/health")
async def health():
    return {"status": "ok", "version": "2"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)
