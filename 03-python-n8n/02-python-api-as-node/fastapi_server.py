"""
fastapi_server.py
─────────────────
Expose Python logic as a FastAPI REST API that n8n calls via HTTP Request node.
This is the recommended production pattern for Python + n8n integration.

n8n → [HTTP Request node] → FastAPI → [your Python logic] → JSON response → n8n

Setup:
    pip install fastapi uvicorn python-dotenv
    python fastapi_server.py

Then in n8n:
    HTTP Request node → POST http://localhost:8000/process
    Body: { "text": "{{ $json.content }}" }
"""

import os
import hashlib
import asyncio
from datetime import datetime
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Python Automation API",
    description="Python logic exposed for n8n workflows",
    version="1.0.0",
)

API_KEY = os.getenv("API_KEY", "dev-secret-change-me")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def require_api_key(key: str = Security(api_key_header)):
    if key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return key

# ── Request / Response models ─────────────────────────────────────────────────

class TextRequest(BaseModel):
    text: str
    options: dict = {}

class ScrapeRequest(BaseModel):
    url: str
    selector: str = "body"

class ProcessResponse(BaseModel):
    success: bool
    data: Any
    duration_ms: float
    timestamp: str

# ── Endpoints (called by n8n HTTP Request node) ───────────────────────────────

@app.get("/health")
async def health():
    """n8n can ping this to check if the server is running."""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@app.post("/text/summarize", response_model=ProcessResponse)
async def summarize_text(req: TextRequest, _=Security(require_api_key)):
    """
    Summarize or process text.
    Replace the logic here with your NLP model, OpenAI call, etc.
    """
    t0 = asyncio.get_event_loop().time()

    # Example processing (replace with real logic)
    words = req.text.split()
    sentences = req.text.split(".")

    result = {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "summary": " ".join(words[:30]) + "..." if len(words) > 30 else req.text,
        "hash": hashlib.md5(req.text.encode()).hexdigest()[:8],
    }

    duration = (asyncio.get_event_loop().time() - t0) * 1000

    return ProcessResponse(
        success=True,
        data=result,
        duration_ms=round(duration, 2),
        timestamp=datetime.utcnow().isoformat(),
    )


@app.post("/data/transform", response_model=ProcessResponse)
async def transform_data(payload: dict, _=Security(require_api_key)):
    """
    Transform arbitrary JSON data.
    n8n sends: { "items": [...], "rules": { "rename": {...}, "drop": [...] } }
    """
    t0 = asyncio.get_event_loop().time()

    items = payload.get("items", [])
    rules = payload.get("rules", {})

    # Apply rename rules
    renamed_fields = rules.get("rename", {})
    # Apply drop rules
    drop_fields = set(rules.get("drop", []))

    transformed = []
    for item in items:
        new_item = {}
        for k, v in item.items():
            if k in drop_fields:
                continue
            new_key = renamed_fields.get(k, k)
            new_item[new_key] = v
        transformed.append(new_item)

    duration = (asyncio.get_event_loop().time() - t0) * 1000

    return ProcessResponse(
        success=True,
        data={"items": transformed, "count": len(transformed)},
        duration_ms=round(duration, 2),
        timestamp=datetime.utcnow().isoformat(),
    )


@app.post("/scrape/extract")
async def extract_data(req: ScrapeRequest, _=Security(require_api_key)):
    """
    Scrape a URL and return extracted data.
    Called from n8n when you need Python scraping in a workflow.
    """
    import httpx
    from bs4 import BeautifulSoup

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(req.url, headers={"User-Agent": "n8n-python-bot/1.0"})
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        elements = soup.select(req.selector)

        return {
            "success": True,
            "url": req.url,
            "selector": req.selector,
            "count": len(elements),
            "texts": [el.get_text(strip=True) for el in elements[:20]],
            "timestamp": datetime.utcnow().isoformat(),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("🚀 Python API server starting…")
    print(f"   API Key: {API_KEY}")
    print("   Docs:    http://localhost:8000/docs\n")
    uvicorn.run("fastapi_server:app", host="0.0.0.0", port=8000, reload=True)
