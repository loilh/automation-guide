"""
Automated Weekly Report
────────────────────────
Reads CSV sales data → analyzes with Pandas → generates HTML report
→ emails it every Monday morning.

Demo: generates synthetic data if no CSV file is found.

Usage:
    pip install -r requirements.txt
    cp .env.example .env
    python main.py
"""

import os
import io
import smtplib
import random
import logging
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────

EMAIL_FROM    = os.getenv("EMAIL_FROM", "report@example.com")
EMAIL_TO      = os.getenv("EMAIL_TO", "").split(",")
SMTP_HOST     = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT     = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER     = os.getenv("SMTP_USER", "")
SMTP_PASS     = os.getenv("SMTP_PASS", "")
DATA_CSV      = Path(os.getenv("DATA_CSV", "sales_data.csv"))


# ── Data Generation (demo) ────────────────────────────────────────────────────

def generate_sample_data() -> pd.DataFrame:
    """Create realistic sample sales data for the demo."""
    random.seed(42)
    products = ["Laptop Pro", "Wireless Mouse", "USB-C Hub", "Monitor 4K", "Keyboard"]
    regions  = ["North", "South", "East", "West"]

    rows = []
    for i in range(7):  # last 7 days
        date = datetime.today() - timedelta(days=6 - i)
        for _ in range(random.randint(8, 20)):
            product = random.choice(products)
            price = {"Laptop Pro": 1299, "Wireless Mouse": 49, "USB-C Hub": 79,
                     "Monitor 4K": 599, "Keyboard": 129}[product]
            qty = random.randint(1, 5)
            rows.append({
                "date": date.strftime("%Y-%m-%d"),
                "product": product,
                "region": random.choice(regions),
                "quantity": qty,
                "unit_price": price,
                "revenue": qty * price,
            })
    return pd.DataFrame(rows)


def load_data() -> pd.DataFrame:
    """Load sales data from CSV (generates demo data if file missing)."""
    if DATA_CSV.exists():
        log.info(f"Loading data from {DATA_CSV}")
        df = pd.read_csv(DATA_CSV, parse_dates=["date"])
    else:
        log.info("No CSV found — generating sample data for demo")
        df = generate_sample_data()
        df.to_csv(DATA_CSV, index=False)
        log.info(f"Sample data saved to {DATA_CSV}")
    return df


# ── Analysis ──────────────────────────────────────────────────────────────────

def analyze(df: pd.DataFrame) -> dict:
    """Run Pandas analysis and return summary metrics."""
    today = datetime.today()
    week_ago = today - timedelta(days=7)

    # Filter to last 7 days
    df["date"] = pd.to_datetime(df["date"])
    weekly = df[df["date"] >= week_ago]

    total_revenue = weekly["revenue"].sum()
    total_orders  = len(weekly)
    avg_order     = total_revenue / total_orders if total_orders else 0

    # Top products by revenue
    by_product = (
        weekly.groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    # Revenue by region
    by_region = (
        weekly.groupby("region")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    # Daily trend
    daily = (
        weekly.groupby("date")["revenue"]
        .sum()
        .reset_index()
        .rename(columns={"date": "Date", "revenue": "Revenue ($)"})
    )
    daily["Date"] = daily["Date"].dt.strftime("%a %b %d")

    # Week-over-week comparison (if we have 2 weeks of data)
    prev_week_start = week_ago - timedelta(days=7)
    prev_weekly = df[(df["date"] >= prev_week_start) & (df["date"] < week_ago)]
    prev_revenue = prev_weekly["revenue"].sum()
    wow_change = ((total_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue else 0

    return {
        "period": f"{week_ago.strftime('%b %d')} – {today.strftime('%b %d, %Y')}",
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "avg_order_value": avg_order,
        "wow_change": wow_change,
        "by_product": by_product,
        "by_region": by_region,
        "daily_trend": daily,
    }


# ── HTML Report Generation ────────────────────────────────────────────────────

def df_to_html_table(df: pd.DataFrame, value_col: str = "revenue") -> str:
    """Convert a DataFrame to a styled HTML table."""
    rows = ""
    for _, row in df.iterrows():
        cols = "".join(f"<td style='padding:8px 12px; border-bottom:1px solid #eee'>{v:,.0f}$ "
                       if col == value_col else f"<td style='padding:8px 12px; border-bottom:1px solid #eee'>{v}"
                       for col, v in row.items())
        rows += f"<tr>{cols}</tr>"

    headers = "".join(
        f"<th style='padding:10px 12px; text-align:left; background:#f8f9fa; "
        f"border-bottom:2px solid #dee2e6'>{col}</th>"
        for col in df.columns
    )
    return f"""
    <table style="width:100%; border-collapse:collapse; font-size:14px">
        <thead><tr>{headers}</tr></thead>
        <tbody>{rows}</tbody>
    </table>"""


def generate_html(metrics: dict) -> str:
    """Generate a styled HTML email report."""
    wow_color = "#28a745" if metrics["wow_change"] >= 0 else "#dc3545"
    wow_arrow = "▲" if metrics["wow_change"] >= 0 else "▼"

    product_table = df_to_html_table(metrics["by_product"])
    region_table  = df_to_html_table(metrics["by_region"])
    daily_table   = df_to_html_table(metrics["daily_trend"], value_col="Revenue ($)")

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
             background:#f4f4f4; margin:0; padding:20px">

  <div style="max-width:640px; margin:0 auto; background:#fff; border-radius:8px; overflow:hidden">

    <!-- Header -->
    <div style="background:linear-gradient(135deg,#667eea,#764ba2); padding:32px; color:#fff">
      <h1 style="margin:0; font-size:24px">📊 Weekly Sales Report</h1>
      <p style="margin:8px 0 0; opacity:0.85">{metrics['period']}</p>
    </div>

    <!-- KPIs -->
    <div style="padding:24px; display:flex; gap:16px; flex-wrap:wrap">
      <div style="flex:1; min-width:140px; background:#f8f9fa; border-radius:8px; padding:16px; text-align:center">
        <div style="font-size:28px; font-weight:700; color:#333">${metrics['total_revenue']:,.0f}</div>
        <div style="font-size:12px; color:#666; margin-top:4px">Total Revenue</div>
      </div>
      <div style="flex:1; min-width:140px; background:#f8f9fa; border-radius:8px; padding:16px; text-align:center">
        <div style="font-size:28px; font-weight:700; color:#333">{metrics['total_orders']}</div>
        <div style="font-size:12px; color:#666; margin-top:4px">Total Orders</div>
      </div>
      <div style="flex:1; min-width:140px; background:#f8f9fa; border-radius:8px; padding:16px; text-align:center">
        <div style="font-size:28px; font-weight:700; color:#333">${metrics['avg_order_value']:,.0f}</div>
        <div style="font-size:12px; color:#666; margin-top:4px">Avg Order Value</div>
      </div>
      <div style="flex:1; min-width:140px; background:#f8f9fa; border-radius:8px; padding:16px; text-align:center">
        <div style="font-size:28px; font-weight:700; color:{wow_color}">{wow_arrow} {abs(metrics['wow_change']):.1f}%</div>
        <div style="font-size:12px; color:#666; margin-top:4px">vs Last Week</div>
      </div>
    </div>

    <!-- Daily Trend -->
    <div style="padding:0 24px 24px">
      <h2 style="font-size:16px; color:#333; margin-bottom:12px">📈 Daily Revenue</h2>
      {daily_table}
    </div>

    <!-- Top Products -->
    <div style="padding:0 24px 24px">
      <h2 style="font-size:16px; color:#333; margin-bottom:12px">🏆 Top Products</h2>
      {product_table}
    </div>

    <!-- By Region -->
    <div style="padding:0 24px 24px">
      <h2 style="font-size:16px; color:#333; margin-bottom:12px">🌍 Revenue by Region</h2>
      {region_table}
    </div>

    <!-- Footer -->
    <div style="background:#f8f9fa; padding:16px 24px; text-align:center;
                font-size:12px; color:#999; border-top:1px solid #eee">
      Auto-generated by Python Automation • {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}
    </div>
  </div>
</body>
</html>"""


# ── Email Sending ──────────────────────────────────────────────────────────────

def send_email(subject: str, html_body: str, attachment_path: Path = None):
    """Send HTML email via SMTP."""
    if not SMTP_USER or not SMTP_PASS:
        log.warning("SMTP not configured — printing report to stdout instead")
        print("\n" + "=" * 60)
        print("EMAIL REPORT (not sent — configure SMTP in .env)")
        print("=" * 60)
        print(f"Subject: {subject}")
        print(f"To: {', '.join(EMAIL_TO)}")
        print("(HTML report generated — configure SMTP to email it)")
        return

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = EMAIL_FROM
    msg["To"] = ", ".join(EMAIL_TO)

    msg.attach(MIMEText(html_body, "html"))

    # Optional CSV attachment
    if attachment_path and attachment_path.exists():
        with open(attachment_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename={attachment_path.name}")
            msg.attach(part)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())
        log.info(f"✅ Report emailed to {', '.join(EMAIL_TO)}")


# ── Main ──────────────────────────────────────────────────────────────────────

def run_report():
    """Generate and send the weekly report."""
    log.info("📊 Generating weekly report…")

    df = load_data()
    metrics = analyze(df)

    log.info(f"  Period: {metrics['period']}")
    log.info(f"  Revenue: ${metrics['total_revenue']:,.0f}")
    log.info(f"  Orders: {metrics['total_orders']}")
    log.info(f"  WoW: {metrics['wow_change']:+.1f}%")

    html = generate_html(metrics)

    # Save report to file
    report_path = Path(f"report_{datetime.today().strftime('%Y-%m-%d')}.html")
    report_path.write_text(html)
    log.info(f"  Report saved to {report_path}")

    # Send email
    subject = f"Weekly Sales Report — {metrics['period']}"
    send_email(subject, html, attachment_path=DATA_CSV)

    return {"status": "sent", "period": metrics["period"], "revenue": metrics["total_revenue"]}


if __name__ == "__main__":
    result = run_report()
    print(f"\n✅ Done: {result}")
