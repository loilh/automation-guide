# 📧 Project 3: AI Email Assistant

## What it Does

Reads incoming emails, uses GPT to classify urgency and intent, generates a suggested reply, then routes to the right person or auto-replies for simple cases.

```
[Gmail / IMAP] → [Fetch unread emails]
                          │
                  [GPT: classify + summarize + draft reply]
                          │
              ┌───────────┼───────────┐
           urgent?     sales?      spam?
              │           │           │
        [Slack alert] [CRM save] [archive]
              │
       [Draft reply in Gmail]
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in OPENAI_API_KEY, IMAP_* credentials
python main.py
```

## Architecture

This script can run as:
- **Standalone:** `python main.py` — checks once and exits
- **Scheduled:** wrap in APScheduler or a cron job
- **n8n node:** call via HTTP Request after Gmail Trigger
