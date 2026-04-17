#!/usr/bin/env python3
"""
Simple HTTP server without FastAPI caching issues
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import httpx
import random
import sys

class ImageHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/v1/image/random-freepik":
            try:
                # Get random image
                prompts = ["beautiful sunset", "modern office", "nature forest", "technology", "city"]
                prompt = random.choice(prompts)

                response = httpx.get(
                    "https://api.freepik.com/v1/resources",
                    params={"query": prompt, "count": 1},
                    headers={"X-Freepik-API-Key": "FPSX824b96857f352ae015ef799a1ef50837"},
                    timeout=60
                )

                if response.status_code == 200:
                    data = response.json()
                    if data.get("data"):
                        img = data["data"][0]
                        # Get direct image URL
                        print(f"DEBUG - Image structure: {list(img.keys())}", file=sys.stderr)
                        if "image" in img:
                            print(f"DEBUG - Image.source: {img['image'].get('source')}", file=sys.stderr)

                        image_url = img["image"]["source"]["url"]
                        print(f"DEBUG - Image URL: {image_url}", file=sys.stderr)

                        result = {
                            "success": True,
                            "message": "Image found",
                            "data": {
                                "image_url": image_url,
                                "external_id": img.get("id"),
                                "prompt": prompt,
                                "provider": "freepik",
                                "title": img.get("title")
                            }
                        }

                        self.send_response(200)
                        self.send_header("Content-Type", "application/json")
                        self.send_header("Access-Control-Allow-Origin", "*")
                        self.end_headers()
                        self.wfile.write(json.dumps(result).encode())
                        return

                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "message": "No images"}).encode())

            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "message": str(e)}).encode())

        elif self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())

        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}", file=sys.stderr)

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8002), ImageHandler)
    print("Server running on http://127.0.0.1:8002")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
