# 📉 Project 1: Price Monitor & Telegram Alert

## What it Does

Scrapes product prices from a website every hour. When a price drops below your target, sends a Telegram message instantly.

```
[APScheduler] ──→ [Scraper] ──→ [Price DB (JSON)]
                       │
                  price dropped?
                       │ YES
                  [Telegram Alert]
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
python main.py
```

### Get Telegram credentials
1. Message @BotFather on Telegram → `/newbot` → copy token
2. Message your bot → open `https://api.telegram.org/bot<TOKEN>/getUpdates` → copy `chat.id`

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Price Monitor                     │
│                                                      │
│  prices.json (persistent price history)             │
│                                                      │
│  Every 1 hour:                                       │
│    scrape_price(url) → compare to last price         │
│    if drop > threshold → send_telegram_alert()       │
│                                                      │
│  n8n optional:                                       │
│    Schedule Trigger → HTTP Request (your FastAPI)    │
│    → IF price_dropped → Telegram node                │
└─────────────────────────────────────────────────────┘
```

## n8n Workflow
Import `n8n-workflow.json` to schedule this via n8n instead of APScheduler.
