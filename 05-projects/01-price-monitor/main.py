"""
Price Monitor & Telegram Alert
──────────────────────────────
Scrapes a product price on a schedule. Sends a Telegram message
when the price drops below your target threshold.

Demo uses books.toscrape.com (no login needed, safe to scrape).
Swap scrape_price() for any real e-commerce site.

Usage:
    cp .env.example .env   # fill in TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
    pip install -r requirements.txt
    python main.py
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path

import requests
import httpx
from bs4 import BeautifulSoup
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
TARGET_URL = os.getenv(
    "TARGET_URL",
    "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
)
PRICE_THRESHOLD = float(os.getenv("PRICE_THRESHOLD", "60.00"))
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))
PRICE_DB_PATH = Path("prices.json")

# ── Price Database (simple JSON file) ─────────────────────────────────────────

def load_price_db() -> dict:
    if PRICE_DB_PATH.exists():
        return json.loads(PRICE_DB_PATH.read_text())
    return {}


def save_price_db(db: dict):
    PRICE_DB_PATH.write_text(json.dumps(db, indent=2))


# ── Scraper ────────────────────────────────────────────────────────────────────

def scrape_price(url: str) -> dict | None:
    """
    Scrape price and product name from a books.toscrape.com product page.
    Returns: {"name": str, "price": float, "url": str} or None on error.
    """
    try:
        headers = {"User-Agent": "Mozilla/5.0 (PriceMonitor/1.0)"}
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        # Books.toscrape.com specific selectors
        name_el = soup.select_one("h1")
        price_el = soup.select_one("p.price_color")

        if not name_el or not price_el:
            log.error("Could not find price/name elements on page")
            return None

        name = name_el.get_text(strip=True)
        price_text = price_el.get_text(strip=True)
        # Remove currency symbols: "£51.77" → 51.77
        price = float("".join(c for c in price_text if c.isdigit() or c == "."))

        return {"name": name, "price": price, "url": url}

    except Exception as e:
        log.error(f"Scraping failed: {e}")
        return None


# ── Telegram Notifications ────────────────────────────────────────────────────

def send_telegram(message: str) -> bool:
    """Send a message via Telegram Bot API."""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        log.warning("Telegram not configured — would send: " + message[:80])
        return False

    try:
        resp = httpx.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "HTML",
            },
            timeout=10,
        )
        resp.raise_for_status()
        log.info("✅ Telegram message sent")
        return True
    except Exception as e:
        log.error(f"Telegram send failed: {e}")
        return False


def send_price_alert(product: dict, old_price: float, new_price: float):
    drop_pct = (old_price - new_price) / old_price * 100
    message = (
        f"📉 <b>Price Drop Alert!</b>\n\n"
        f"<b>{product['name']}</b>\n"
        f"Old price: <s>${old_price:.2f}</s>\n"
        f"New price: <b>${new_price:.2f}</b> ({drop_pct:.1f}% off)\n\n"
        f"<a href='{product['url']}'>View product →</a>"
    )
    send_telegram(message)


def send_threshold_alert(product: dict, price: float):
    message = (
        f"🎯 <b>Target Price Reached!</b>\n\n"
        f"<b>{product['name']}</b>\n"
        f"Current price: <b>${price:.2f}</b>\n"
        f"Your target: ${PRICE_THRESHOLD:.2f}\n\n"
        f"<a href='{product['url']}'>Buy now →</a>"
    )
    send_telegram(message)


# ── Main Check Logic ───────────────────────────────────────────────────────────

def check_price():
    """Run one price check cycle."""
    log.info(f"Checking price at {TARGET_URL}")

    data = scrape_price(TARGET_URL)
    if not data:
        return

    db = load_price_db()
    url_key = TARGET_URL
    now = datetime.utcnow().isoformat()

    current_price = data["price"]
    product_name = data["name"]

    log.info(f"  {product_name}: ${current_price:.2f}")

    # First check — just record
    if url_key not in db:
        db[url_key] = {
            "name": product_name,
            "history": [{"price": current_price, "timestamp": now}],
            "lowest_seen": current_price,
        }
        save_price_db(db)
        log.info(f"  First check — recorded price ${current_price:.2f}")

        # Check if already at threshold
        if current_price <= PRICE_THRESHOLD:
            send_threshold_alert(data, current_price)
        return

    entry = db[url_key]
    last_price = entry["history"][-1]["price"]

    # Record new data point
    entry["history"].append({"price": current_price, "timestamp": now})
    entry["history"] = entry["history"][-100:]  # keep last 100 checks

    # Alert: price dropped compared to last check
    if current_price < last_price:
        log.info(f"  ⬇️  Price dropped: ${last_price:.2f} → ${current_price:.2f}")
        send_price_alert(data, last_price, current_price)

    # Alert: reached target threshold
    if current_price <= PRICE_THRESHOLD and last_price > PRICE_THRESHOLD:
        log.info(f"  🎯 Target price reached: ${current_price:.2f} ≤ ${PRICE_THRESHOLD:.2f}")
        send_threshold_alert(data, current_price)

    # Track lowest
    if current_price < entry.get("lowest_seen", float("inf")):
        entry["lowest_seen"] = current_price
        log.info(f"  🏆 New lowest price: ${current_price:.2f}")

    db[url_key] = entry
    save_price_db(db)


# ── Entry Point ────────────────────────────────────────────────────────────────

def main():
    print("📉 Price Monitor Started")
    print(f"   Target URL: {TARGET_URL}")
    print(f"   Price threshold: ${PRICE_THRESHOLD:.2f}")
    print(f"   Check interval: every {CHECK_INTERVAL_MINUTES} minutes")
    print(f"   Telegram: {'configured ✅' if TELEGRAM_TOKEN else 'not configured ⚠️'}\n")

    # Run once immediately
    check_price()

    # Then schedule recurring checks
    scheduler = BlockingScheduler(timezone="UTC")
    scheduler.add_job(
        check_price,
        trigger=IntervalTrigger(minutes=CHECK_INTERVAL_MINUTES),
        id="price_check",
        name="Price Check",
        max_instances=1,
    )

    print(f"\n⏰ Scheduler running. Next check in {CHECK_INTERVAL_MINUTES} minutes.")
    print("   Press Ctrl+C to stop.\n")

    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\n👋 Price monitor stopped.")


if __name__ == "__main__":
    main()
