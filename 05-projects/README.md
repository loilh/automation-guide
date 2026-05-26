# 🚀 05 · Real-World Automation Projects

> Apply everything you've learned. Each project is complete and runnable end-to-end.

## Projects

| # | Project | Stack | What you build |
|---|---------|-------|---------------|
| [01](./01-price-monitor/) | Price Monitor & Alert | Python + BeautifulSoup + n8n + Telegram | Scrape prices, detect drops, alert via Telegram |
| [02](./02-auto-report/) | Automated Weekly Report | Python + Pandas + n8n + Email | Analyze data, generate HTML report, email it |
| [03](./03-ai-email-assistant/) | AI Email Assistant | Python + OpenAI + n8n + Gmail | Classify, summarize, and draft replies for emails |
| [04](./04-slack-bot/) | Slack Automation Bot | Python + Slack SDK + n8n | Commands, alerts, and interactive messages in Slack |
| [05](./05-web-scraper-pipeline/) | Web Scraper → Google Sheets | Python + Playwright + n8n + Sheets | Scrape → process → store data in Google Sheets |

## How Each Project is Structured

```
project-name/
├── README.md           ← What it does, setup steps, architecture diagram
├── requirements.txt    ← Python dependencies
├── .env.example        ← Required environment variables
├── main.py             ← Main Python script (runnable)
└── n8n-workflow.json   ← Import into n8n for visual orchestration
```

## Quick Start

1. Pick a project folder
2. Follow `README.md` setup steps
3. Copy `.env.example` → `.env` and fill in your keys
4. `pip install -r requirements.txt`
5. `python main.py`
6. Import `n8n-workflow.json` into n8n for scheduling/orchestration
