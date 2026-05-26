"""
Slack Automation Bot
────────────────────
Slash commands + scheduled digests + alert webhooks using Slack Bolt (Socket Mode).

Commands:
  /report     → post a metrics summary
  /status     → check service health
  /summarize  → AI-summarize text you provide

Events:
  @bot mention → friendly reply

Scheduled:
  Daily 9 AM → morning digest

Usage:
    pip install -r requirements.txt
    cp .env.example .env
    python main.py

Demo mode: runs without Slack credentials, printing to console.
"""

import os
import logging
import random
from datetime import datetime
from threading import Thread

from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.WARNING)
log = logging.getLogger(__name__)

SLACK_BOT_TOKEN    = os.getenv("SLACK_BOT_TOKEN", "")
SLACK_APP_TOKEN    = os.getenv("SLACK_APP_TOKEN", "")
OPENAI_API_KEY     = os.getenv("OPENAI_API_KEY", "")
DEFAULT_CHANNEL    = os.getenv("DEFAULT_CHANNEL", "#general")
ALERT_CHANNEL      = os.getenv("ALERT_CHANNEL", "#alerts")


# ── Simulated Metrics (replace with real data) ────────────────────────────────

def get_metrics() -> dict:
    return {
        "active_users":  random.randint(1200, 1500),
        "api_calls_24h": random.randint(45000, 60000),
        "error_rate":    round(random.uniform(0.1, 0.5), 2),
        "p99_latency_ms": random.randint(180, 320),
        "revenue_today": round(random.uniform(8000, 15000), 2),
    }


def get_service_status() -> list[dict]:
    services = ["API Gateway", "Database", "Cache (Redis)", "Queue (RabbitMQ)", "AI Service"]
    statuses = []
    for svc in services:
        is_ok = random.random() > 0.1  # 90% chance healthy
        statuses.append({
            "name": svc,
            "status": "healthy" if is_ok else "degraded",
            "latency_ms": random.randint(5, 200) if is_ok else random.randint(800, 3000),
        })
    return statuses


# ── Block Kit Message Builders ─────────────────────────────────────────────────

def build_report_blocks(metrics: dict) -> list:
    wow = random.uniform(-5, 15)
    wow_str = f"{'↑' if wow >= 0 else '↓'} {abs(wow):.1f}% vs yesterday"
    return [
        {"type": "header", "text": {"type": "plain_text", "text": "📊 Daily Metrics Report"}},
        {"type": "context", "elements": [
            {"type": "mrkdwn", "text": f"*{datetime.now().strftime('%A, %B %d %Y')}*"}
        ]},
        {"type": "divider"},
        {"type": "section", "fields": [
            {"type": "mrkdwn", "text": f"*👥 Active Users*\n{metrics['active_users']:,}"},
            {"type": "mrkdwn", "text": f"*📡 API Calls (24h)*\n{metrics['api_calls_24h']:,}"},
            {"type": "mrkdwn", "text": f"*❌ Error Rate*\n{metrics['error_rate']}%"},
            {"type": "mrkdwn", "text": f"*⚡ P99 Latency*\n{metrics['p99_latency_ms']}ms"},
        ]},
        {"type": "section", "text": {
            "type": "mrkdwn",
            "text": f"*💰 Revenue Today:* ${metrics['revenue_today']:,.2f}  _{wow_str}_"
        }},
    ]


def build_status_blocks(services: list[dict]) -> list:
    all_ok = all(s["status"] == "healthy" for s in services)
    header_emoji = "✅" if all_ok else "⚠️"
    header_text = "All Systems Operational" if all_ok else "Degraded Performance Detected"

    rows = []
    for svc in services:
        icon = "🟢" if svc["status"] == "healthy" else "🔴"
        rows.append(f"{icon} *{svc['name']}*  `{svc['latency_ms']}ms`")

    return [
        {"type": "header", "text": {"type": "plain_text", "text": f"{header_emoji} System Status"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": "\n".join(rows)}},
        {"type": "context", "elements": [
            {"type": "mrkdwn", "text": f"Last checked: {datetime.now().strftime('%H:%M:%S UTC')}"}
        ]},
    ]


# ── AI Summarizer ──────────────────────────────────────────────────────────────

def ai_summarize(text: str) -> str:
    if not OPENAI_API_KEY:
        return f"_(OpenAI not configured — would summarize: {text[:100]}…)_"
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Summarize the following text in 2-3 concise bullet points. Use Slack mrkdwn format."},
                {"role": "user", "content": text},
            ],
            max_tokens=300,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"Summarization error: {e}"


# ── Slack Bot (Socket Mode) ────────────────────────────────────────────────────

def run_slack_bot():
    """Run the actual Slack bot using Bolt + Socket Mode."""
    from slack_bolt import App
    from slack_bolt.adapter.socket_mode import SocketModeHandler

    app = App(token=SLACK_BOT_TOKEN)

    @app.command("/report")
    def handle_report(ack, respond):
        ack()
        metrics = get_metrics()
        respond(blocks=build_report_blocks(metrics), text="Daily Metrics Report")

    @app.command("/status")
    def handle_status(ack, respond):
        ack()
        services = get_service_status()
        respond(blocks=build_status_blocks(services), text="System Status")

    @app.command("/summarize")
    def handle_summarize(ack, respond, command):
        ack()
        text = command.get("text", "").strip()
        if not text:
            respond("Please provide text to summarize: `/summarize <your text>`")
            return
        respond(f"🤖 Summarizing…\n\n{ai_summarize(text)}")

    @app.event("app_mention")
    def handle_mention(event, say):
        user = event.get("user", "there")
        say(f"Hey <@{user}>! 👋 I'm your automation bot. Try `/report`, `/status`, or `/summarize <text>`.")

    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    print("⚡ Slack bot running in Socket Mode!")
    handler.start()


# ── Scheduled Morning Digest ──────────────────────────────────────────────────

def run_scheduler():
    from apscheduler.schedulers.blocking import BlockingScheduler
    from apscheduler.triggers.cron import CronTrigger
    from slack_sdk import WebClient

    slack = WebClient(token=SLACK_BOT_TOKEN)

    def send_morning_digest():
        metrics = get_metrics()
        blocks = [
            {"type": "header", "text": {"type": "plain_text", "text": "☀️ Good Morning! Here's your daily digest"}},
        ] + build_report_blocks(metrics) + [{"type": "divider"}] + build_status_blocks(get_service_status())

        slack.chat_postMessage(channel=DEFAULT_CHANNEL, blocks=blocks, text="Morning digest")
        log.info("Morning digest sent")

    scheduler = BlockingScheduler(timezone="Asia/Ho_Chi_Minh")
    scheduler.add_job(send_morning_digest, CronTrigger(hour=9, minute=0), id="morning_digest")
    scheduler.start()


# ── Demo Mode (no Slack credentials) ─────────────────────────────────────────

def run_demo():
    """Simulate bot behavior in terminal without Slack."""
    print("\n🤖 DEMO MODE (Slack not configured)\n")

    # Simulate /report
    print("─── /report command ───")
    metrics = get_metrics()
    print(f"📊 Daily Report — {datetime.now().strftime('%B %d, %Y')}")
    print(f"  👥 Active Users: {metrics['active_users']:,}")
    print(f"  📡 API Calls (24h): {metrics['api_calls_24h']:,}")
    print(f"  ❌ Error Rate: {metrics['error_rate']}%")
    print(f"  ⚡ P99 Latency: {metrics['p99_latency_ms']}ms")
    print(f"  💰 Revenue Today: ${metrics['revenue_today']:,.2f}")

    # Simulate /status
    print("\n─── /status command ───")
    for svc in get_service_status():
        icon = "🟢" if svc["status"] == "healthy" else "🔴"
        print(f"  {icon} {svc['name']}: {svc['status']} ({svc['latency_ms']}ms)")

    # Simulate /summarize
    print("\n─── /summarize command ───")
    sample_text = "Python is a high-level programming language known for readability. It supports multiple paradigms and has a large ecosystem of libraries for data science, web development, and automation."
    print(f"Input: {sample_text[:60]}…")
    print(f"Summary: {ai_summarize(sample_text)}")

    print("\n💡 Configure SLACK_BOT_TOKEN + SLACK_APP_TOKEN in .env to run the real bot.")


# ── Entry Point ────────────────────────────────────────────────────────────────

def main():
    print("💬 Slack Automation Bot")
    print(f"   Slack: {'configured ✅' if SLACK_BOT_TOKEN else 'not configured (demo mode)'}")
    print(f"   OpenAI: {'configured ✅' if OPENAI_API_KEY else 'not configured'}\n")

    if not SLACK_BOT_TOKEN or not SLACK_APP_TOKEN:
        run_demo()
        return

    # Run scheduler in background thread, bot in main thread
    scheduler_thread = Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

    run_slack_bot()


if __name__ == "__main__":
    main()
