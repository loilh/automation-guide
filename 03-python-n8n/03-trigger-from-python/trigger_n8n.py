"""
trigger_n8n.py
──────────────
Trigger n8n workflows from Python by calling n8n's webhook URLs.
Use this when Python detects an event and needs n8n to handle the response.

Pattern:
    Python (detects event)
        │
        └──→ POST to n8n webhook URL
                 │
             n8n workflow runs (Slack alert, save to DB, email, etc.)

Setup:
    1. In n8n: add a Webhook node → copy the webhook URL
    2. Set N8N_WEBHOOK_URL in .env
    pip install httpx python-dotenv
    python trigger_n8n.py
"""

import os
import json
import time
import logging
from datetime import datetime
from typing import Any
import httpx
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

N8N_BASE_URL  = os.getenv("N8N_BASE_URL", "http://localhost:5678")
N8N_API_KEY   = os.getenv("N8N_API_KEY", "")   # set in n8n Settings → API


# ── Core trigger function ─────────────────────────────────────────────────────

def trigger_workflow(
    webhook_path: str,
    payload: dict,
    method: str = "POST",
    timeout: float = 30.0,
) -> dict:
    """
    Send data to an n8n webhook to trigger a workflow.

    Args:
        webhook_path: The path part of the webhook URL (e.g. "price-alert")
        payload:      Data to send to n8n
        method:       HTTP method (POST or GET)

    Returns:
        n8n's response JSON (from Respond to Webhook node)
    """
    url = f"{N8N_BASE_URL}/webhook/{webhook_path}"

    try:
        resp = httpx.request(
            method,
            url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=timeout,
        )
        resp.raise_for_status()
        log.info(f"✓ Triggered webhook: {webhook_path} → {resp.status_code}")
        try:
            return resp.json()
        except Exception:
            return {"status": resp.status_code, "body": resp.text}

    except httpx.TimeoutException:
        log.error(f"Webhook timeout: {url}")
        raise
    except httpx.HTTPStatusError as e:
        log.error(f"Webhook error {e.response.status_code}: {e.response.text}")
        raise


# ── Pre-built triggers for common use cases ───────────────────────────────────

def alert_price_drop(product: str, old_price: float, new_price: float, url: str):
    """Trigger n8n to send a price drop alert."""
    return trigger_workflow("price-alert", {
        "event": "price_drop",
        "product": product,
        "old_price": old_price,
        "new_price": new_price,
        "discount_pct": round((old_price - new_price) / old_price * 100, 1),
        "url": url,
        "timestamp": datetime.utcnow().isoformat(),
    })


def notify_task_complete(task_name: str, result: Any, duration_sec: float):
    """Trigger n8n to notify when a long-running task finishes."""
    return trigger_workflow("task-complete", {
        "event": "task_complete",
        "task": task_name,
        "result": result,
        "duration_seconds": duration_sec,
        "timestamp": datetime.utcnow().isoformat(),
    })


def report_error(service: str, error: str, context: dict = None):
    """Trigger n8n to send an error alert."""
    return trigger_workflow("error-alert", {
        "event": "error",
        "service": service,
        "error": error,
        "context": context or {},
        "timestamp": datetime.utcnow().isoformat(),
    })


def send_data_to_workflow(workflow_name: str, data: list[dict]):
    """Send a batch of records to an n8n workflow for processing."""
    return trigger_workflow(f"data-{workflow_name}", {
        "event": "data_batch",
        "count": len(data),
        "items": data,
        "timestamp": datetime.utcnow().isoformat(),
    })


# ── Demo ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("🔗 Triggering n8n workflows from Python\n")

    # Example 1: Price drop detected by scraper → trigger n8n alert
    print("1. Simulating price drop alert…")
    try:
        result = alert_price_drop(
            product="MacBook Air M3",
            old_price=1299.00,
            new_price=999.00,
            url="https://example.com/macbook",
        )
        print(f"   n8n response: {result}")
    except Exception as e:
        print(f"   ⚠️  n8n not running — would send: price drop 23%")

    # Example 2: Long-running job finished
    print("\n2. Simulating task completion notification…")
    t0 = time.time()
    time.sleep(0.1)  # simulate work
    try:
        notify_task_complete(
            task_name="Monthly Report Generation",
            result={"records": 1247, "file": "report_2026-05.xlsx"},
            duration_sec=round(time.time() - t0, 2),
        )
    except Exception:
        print("   ⚠️  n8n not running locally — set N8N_BASE_URL in .env")

    print("\nDone. Set N8N_BASE_URL and create matching webhook nodes in n8n.")
