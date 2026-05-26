# 💬 Project 4: Slack Automation Bot

## What it Does

A Slack bot that responds to slash commands, posts scheduled digests, and sends alerts from your Python automations — all in one.

```
/report        → posts latest metrics to Slack
/status        → checks service health
/summarize     → AI-summarizes a URL or text you paste
Scheduled      → daily digest at 9:00 AM
Webhook alert  → any Python script can trigger alerts
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in SLACK_BOT_TOKEN, SLACK_APP_TOKEN, OPENAI_API_KEY
python main.py
```

### Create a Slack App
1. Go to https://api.slack.com/apps → Create New App → From Scratch
2. Enable **Socket Mode** → get App Token (`xapp-...`)
3. Add **Bot Token Scopes:** `chat:write`, `commands`, `app_mentions:read`
4. Install app to workspace → get Bot Token (`xoxb-...`)
5. Add Slash Commands: `/report`, `/status`, `/summarize`
6. Enable **Event Subscriptions** → subscribe to `app_mention`
