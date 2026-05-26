"""
slack_notify.py
───────────────
Send Slack messages, alerts, and rich notifications from Python.

Setup:
    1. Go to https://api.slack.com/apps → Create app → From scratch
    2. Add OAuth scope: chat:write, files:write
    3. Install to workspace → copy Bot Token
    4. Invite bot to channel: /invite @YourBot

    pip install slack-sdk python-dotenv

    .env file:
        SLACK_BOT_TOKEN=xoxb-your-token
        SLACK_CHANNEL=#general
"""

import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

load_dotenv()

client = WebClient(token=os.environ["SLACK_BOT_TOKEN"])
DEFAULT_CHANNEL = os.getenv("SLACK_CHANNEL", "#general")


# ── Simple text message ───────────────────────────────────────────────────────
def send_message(text: str, channel: str = DEFAULT_CHANNEL) -> dict:
    """Send a plain text message."""
    try:
        result = client.chat_postMessage(channel=channel, text=text)
        print(f"✓ Message sent to {channel}")
        return result
    except SlackApiError as e:
        print(f"❌ Slack error: {e.response['error']}")
        raise


# ── Rich Block Kit message ────────────────────────────────────────────────────
def send_alert(
    title: str,
    message: str,
    level: str = "info",   # "info" | "warning" | "error" | "success"
    channel: str = DEFAULT_CHANNEL,
    fields: dict = None,
) -> dict:
    """
    Send a rich formatted alert using Block Kit.

    Args:
        title:   Bold header text
        message: Main body text
        level:   Color of the sidebar (info=blue, warning=yellow, error=red, success=green)
        fields:  Optional dict of key-value pairs to show as fields
    """
    colors = {
        "info": "#36a64f",
        "warning": "#ffcc00",
        "error": "#e01e5a",
        "success": "#2eb67d",
    }
    icons = {"info": "ℹ️", "warning": "⚠️", "error": "🚨", "success": "✅"}

    attachment = {
        "color": colors.get(level, "#36a64f"),
        "blocks": [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": f"{icons[level]} {title}"},
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": message},
            },
        ],
    }

    # Add optional fields (displayed in 2 columns)
    if fields:
        attachment["blocks"].append({
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*{k}*\n{v}"}
                for k, v in fields.items()
            ],
        })

    # Add timestamp footer
    attachment["blocks"].append({
        "type": "context",
        "elements": [
            {"type": "mrkdwn", "text": f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"}
        ],
    })

    try:
        result = client.chat_postMessage(
            channel=channel,
            text=title,  # fallback for notifications
            attachments=[attachment],
        )
        return result
    except SlackApiError as e:
        print(f"❌ {e.response['error']}")
        raise


# ── File upload ───────────────────────────────────────────────────────────────
def send_file(file_path: str, title: str = None, channel: str = DEFAULT_CHANNEL):
    """Upload a file (CSV, image, PDF) to Slack."""
    path = Path(file_path)
    try:
        result = client.files_upload_v2(
            channel=channel,
            file=str(path),
            title=title or path.name,
        )
        print(f"✓ File '{path.name}' uploaded to {channel}")
        return result
    except SlackApiError as e:
        print(f"❌ {e.response['error']}")
        raise


# ── Demo ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # 1. Simple message
    send_message("👋 Hello from Python automation!")

    # 2. Error alert with fields
    send_alert(
        title="Scraper Failed",
        message="The price scraper encountered an error and stopped.",
        level="error",
        fields={
            "Service": "Price Monitor",
            "Error": "`ConnectionTimeout`",
            "URL": "https://shop.example.com/products",
            "Retry": "In 30 minutes",
        },
    )

    # 3. Success alert
    send_alert(
        title="Daily Report Ready",
        message="The daily analytics report has been generated and saved.",
        level="success",
        fields={
            "Records": "1,247",
            "Duration": "3.2s",
            "Output": "reports/2026-05-26.xlsx",
        },
    )
