# 🐍 01 · Python Automation

> Everything you need to automate tasks with Python — from moving files to scraping the web to sending AI-powered notifications.

## Topics

| # | Topic | Scripts | What you automate |
|---|---|---|---|
| [01](./01-file-and-os/notes.md) | File & OS | file_organizer.py, folder_watcher.py | Downloads cleanup, bulk rename, auto-sort |
| [02](./02-web-scraping/notes.md) | Web Scraping | basic_scraper.py, async_scraper.py | Price tracking, news, job listings |
| [03](./03-apis-and-http/notes.md) | APIs & HTTP | api_client.py, webhook_server.py | Any REST API, receiving webhooks |
| [04](./04-scheduling/notes.md) | Scheduling | apscheduler_example.py | Run scripts on a schedule |
| [05](./05-notifications/notes.md) | Notifications | send_email.py, slack_notify.py | Alert when something happens |
| [06](./06-browser-automation/notes.md) | Browser Automation | playwright_scrape.py, fill_form.py | JS-heavy sites, form filling |

## Setup

```bash
python -m venv venv && source venv/bin/activate
pip install requests beautifulsoup4 httpx playwright apscheduler \
            slack-sdk python-dotenv rich watchdog
playwright install chromium
```
