#!/usr/bin/env python
import asyncio
import httpx
from app.config import settings

async def test_freepik():
    api_key = settings.freepik_api_key
    api_url = settings.freepik_api_url

    print(f"API Key: {api_key[:20]}...")
    print(f"API URL: {api_url}")

    headers = {
        "X-Freepik-API-Key": api_key,
        "Content-Type": "application/json",
    }

    params = {
        "query": "modern office",
        "count": 1
    }

    async with httpx.AsyncClient(timeout=60) as client:
        url = f"{api_url}resources"
        print(f"Calling: {url}")
        print(f"Params: {params}")

        response = await client.get(url, params=params, headers=headers)

        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:500]}")

asyncio.run(test_freepik())
