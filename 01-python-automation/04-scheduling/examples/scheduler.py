"""
scheduler.py
────────────
Run Python tasks on a schedule using APScheduler.
Supports cron, interval, and one-time scheduled jobs.

Usage:
    pip install apscheduler python-dotenv rich
    python scheduler.py

Job types:
  - interval: run every N seconds/minutes/hours
  - cron:     run at specific times (like Unix cron)
  - date:     run once at a specific datetime
"""

import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

# ── Define your tasks here ───────────────────────────────────────────────────

def health_check():
    """Example: ping an endpoint every 5 minutes."""
    import httpx
    try:
        r = httpx.get("https://httpbin.org/get", timeout=10)
        log.info(f"✅ Health check: {r.status_code}")
    except Exception as e:
        log.error(f"❌ Health check failed: {e}")

def daily_report():
    """Example: generate and email a report every day at 8am."""
    log.info("📊 Generating daily report…")
    # Add your report logic here:
    #   data = fetch_from_db()
    #   report = generate_report(data)
    #   send_email(report)
    log.info("✓ Daily report sent")

def cleanup_temp_files():
    """Example: delete old temp files every Sunday at midnight."""
    import shutil
    from pathlib import Path
    tmp = Path("/tmp/myapp")
    if tmp.exists():
        shutil.rmtree(tmp)
        log.info("🗑️  Cleaned up /tmp/myapp")

def heartbeat():
    """Simple heartbeat to prove the scheduler is running."""
    log.info(f"💓 Heartbeat — {datetime.now().strftime('%H:%M:%S')}")


# ── Scheduler setup ───────────────────────────────────────────────────────────

def build_scheduler() -> BlockingScheduler:
    scheduler = BlockingScheduler(timezone="Asia/Ho_Chi_Minh")

    # ── Every 30 seconds (good for testing)
    scheduler.add_job(
        heartbeat,
        trigger=IntervalTrigger(seconds=30),
        id="heartbeat",
        name="Heartbeat",
        replace_existing=True,
    )

    # ── Every 5 minutes: health check
    scheduler.add_job(
        health_check,
        trigger=IntervalTrigger(minutes=5),
        id="health_check",
        name="API Health Check",
        replace_existing=True,
    )

    # ── Every day at 08:00: daily report
    scheduler.add_job(
        daily_report,
        trigger=CronTrigger(hour=8, minute=0),
        id="daily_report",
        name="Daily Report",
        replace_existing=True,
    )

    # ── Every Sunday at 00:00: cleanup
    scheduler.add_job(
        cleanup_temp_files,
        trigger=CronTrigger(day_of_week="sun", hour=0, minute=0),
        id="weekly_cleanup",
        name="Weekly Cleanup",
        replace_existing=True,
    )

    # ── One-time: run once in 10 seconds (for demo)
    run_at = datetime.now() + timedelta(seconds=10)
    scheduler.add_job(
        lambda: log.info("🎯 One-time job fired!"),
        trigger="date",
        run_date=run_at,
        id="one_time_demo",
        name="One-time Demo",
    )

    return scheduler


def main():
    scheduler = build_scheduler()

    # Print scheduled jobs
    print("\n📅 Scheduled jobs:")
    for job in scheduler.get_jobs():
        print(f"   {job.name:25s} — next run: {job.next_run_time}")
    print("\nPress Ctrl+C to stop\n")

    try:
        scheduler.start()
    except KeyboardInterrupt:
        log.info("Scheduler stopped")


if __name__ == "__main__":
    main()
