# 📊 Project 2: Automated Weekly Report via Email

## What it Does

Reads CSV data (sales, metrics, logs), analyzes it with Pandas, generates
a styled HTML report, and emails it automatically every Monday morning.

```
[CSV / data source]
        │
   [Pandas analysis]
        │
  [HTML report generation]
        │
  [Email via SMTP / SendGrid]
        │
   [Your inbox 📧]
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in EMAIL_FROM, EMAIL_TO, SMTP_* or SENDGRID_API_KEY
python main.py
```

## Architecture

```
┌──────────────────────────────────────────────────────┐
│               Auto Report System                      │
│                                                       │
│  load_data()     → reads CSV (or DB, API, etc.)      │
│  analyze()       → Pandas: totals, averages, trends  │
│  generate_html() → styled HTML with tables, summary  │
│  send_email()    → SMTP with HTML body + attachment   │
│                                                       │
│  n8n schedule: every Monday 8:00 AM                  │
│    → HTTP Request (this script as FastAPI)            │
│    → or just Email node directly                      │
└──────────────────────────────────────────────────────┘
```
