# 🔄 Project 5: Web Scraper → Google Sheets Pipeline

## What it Does

Scrapes product data using Playwright (handles JavaScript sites), cleans it with Pandas, then pushes results to Google Sheets automatically. n8n orchestrates the schedule and adds notifications.

```
[Playwright scraper]
         │
   [Pandas cleaning]
         │
   [Google Sheets API]
         │
  [n8n Slack notification]
```

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
# Fill in GOOGLE_SHEETS_ID, GOOGLE_CREDENTIALS_JSON
python main.py
```

### Google Sheets Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a project → enable **Google Sheets API** and **Google Drive API**
3. Create **Service Account** → download JSON key
4. Copy JSON key path to `GOOGLE_CREDENTIALS_JSON` in `.env`
5. Share your Google Sheet with the service account email
6. Copy the Sheet ID from the URL: `https://docs.google.com/spreadsheets/d/<SHEET_ID>/edit`
