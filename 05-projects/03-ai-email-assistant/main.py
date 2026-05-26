"""
AI Email Assistant
──────────────────
Reads emails → GPT classifies intent, urgency, and drafts a reply
→ routes to Slack (urgent), CRM (sales), or auto-replies (FAQ).

Demo mode: runs on sample emails without IMAP or OpenAI if not configured.

Usage:
    pip install -r requirements.txt
    cp .env.example .env   # fill in OPENAI_API_KEY, IMAP_*
    python main.py
"""

import os
import json
import imaplib
import email
import logging
from datetime import datetime
from dataclasses import dataclass
from typing import Optional

from openai import OpenAI
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
IMAP_HOST      = os.getenv("IMAP_HOST", "imap.gmail.com")
IMAP_USER      = os.getenv("IMAP_USER", "")
IMAP_PASS      = os.getenv("IMAP_PASS", "")
IMAP_FOLDER    = os.getenv("IMAP_FOLDER", "INBOX")
MAX_EMAILS     = int(os.getenv("MAX_EMAILS", "10"))
AUTO_REPLY     = os.getenv("AUTO_REPLY", "false").lower() == "true"

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


# ── Email Data Model ───────────────────────────────────────────────────────────

@dataclass
class EmailMessage:
    id: str
    sender: str
    subject: str
    body: str
    received_at: str


class EmailAnalysis(BaseModel):
    """Structured output from GPT email analysis."""
    sender_name: str
    intent: str           # "question" | "complaint" | "sales" | "spam" | "internal" | "other"
    urgency: str          # "low" | "medium" | "high"
    summary: str          # 1-2 sentence summary
    key_questions: list[str]  # specific questions the sender is asking
    suggested_reply: str  # full draft reply
    requires_human: bool  # should a human review this?
    auto_reply_ok: bool   # safe to auto-reply without human review?


# ── IMAP Email Fetching ────────────────────────────────────────────────────────

def fetch_unread_emails() -> list[EmailMessage]:
    """Fetch unread emails via IMAP."""
    if not IMAP_USER or not IMAP_PASS:
        log.warning("IMAP not configured — using sample emails for demo")
        return get_sample_emails()

    try:
        mail = imaplib.IMAP4_SSL(IMAP_HOST)
        mail.login(IMAP_USER, IMAP_PASS)
        mail.select(IMAP_FOLDER)

        _, msg_ids = mail.search(None, "UNSEEN")
        ids = msg_ids[0].split()[-MAX_EMAILS:]  # most recent N emails

        emails = []
        for msg_id in ids:
            _, data = mail.fetch(msg_id, "(RFC822)")
            msg = email.message_from_bytes(data[0][1])

            # Extract body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                        break
            else:
                body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")

            emails.append(EmailMessage(
                id=msg_id.decode(),
                sender=msg.get("From", ""),
                subject=msg.get("Subject", ""),
                body=body[:2000],  # cap at 2000 chars
                received_at=msg.get("Date", ""),
            ))

        mail.close()
        mail.logout()
        log.info(f"Fetched {len(emails)} unread emails")
        return emails

    except Exception as e:
        log.error(f"IMAP error: {e}")
        return get_sample_emails()


def get_sample_emails() -> list[EmailMessage]:
    """Sample emails for demo/testing."""
    return [
        EmailMessage(
            id="1",
            sender="John Smith <john@example.com>",
            subject="Order #12345 not received after 2 weeks",
            body="Hi, I ordered the Pro Laptop 2 weeks ago and it still hasn't arrived. "
                 "The tracking page shows 'In Transit' since May 15. I need this for work. "
                 "Please help ASAP. My order number is #12345. - John",
            received_at=datetime.now().isoformat(),
        ),
        EmailMessage(
            id="2",
            sender="Sarah Lee <sarah@bizcorp.com>",
            subject="Interested in Enterprise Plan",
            body="Hello, we have a team of 50 engineers and are evaluating automation tools. "
                 "Could you send me pricing info for the Enterprise plan? "
                 "We'd also like to schedule a demo next week if possible.",
            received_at=datetime.now().isoformat(),
        ),
        EmailMessage(
            id="3",
            sender="noreply@spam.xyz",
            subject="YOU HAVE WON $1,000,000!!!",
            body="CONGRATULATIONS! You have been selected as our winner. "
                 "Click here to claim your prize immediately: http://spam-link.xyz",
            received_at=datetime.now().isoformat(),
        ),
        EmailMessage(
            id="4",
            sender="Mike Chen <mike@company.com>",
            subject="Q2 report ready for review",
            body="Hi team, the Q2 performance report is ready for your review. "
                 "I've attached the PDF. Please let me know if you have any comments by Friday.",
            received_at=datetime.now().isoformat(),
        ),
    ]


# ── AI Analysis ────────────────────────────────────────────────────────────────

def analyze_email(email_msg: EmailMessage) -> Optional[EmailAnalysis]:
    """Use GPT to classify, summarize, and draft a reply for an email."""
    if not client:
        log.warning("OpenAI not configured — skipping AI analysis")
        return None

    try:
        resp = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an AI email assistant for a software company. "
                        "Analyze customer emails and provide structured responses. "
                        "Be professional, empathetic, and concise in suggested replies. "
                        "Tone: friendly and helpful."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Analyze this email:\n\n"
                        f"From: {email_msg.sender}\n"
                        f"Subject: {email_msg.subject}\n"
                        f"Body:\n{email_msg.body}"
                    ),
                },
            ],
            response_format=EmailAnalysis,
        )
        return resp.choices[0].message.parsed

    except Exception as e:
        log.error(f"GPT analysis failed: {e}")
        return None


# ── Routing Actions ────────────────────────────────────────────────────────────

def route_email(email_msg: EmailMessage, analysis: Optional[EmailAnalysis]):
    """Route the email based on AI classification."""
    log.info(f"\n{'='*50}")
    log.info(f"📧 From: {email_msg.sender}")
    log.info(f"   Subject: {email_msg.subject}")

    if not analysis:
        log.info("   ⚠️  No AI analysis — flagging for manual review")
        return

    log.info(f"   Intent: {analysis.intent.upper()}")
    log.info(f"   Urgency: {analysis.urgency.upper()}")
    log.info(f"   Summary: {analysis.summary}")
    log.info(f"   Requires human: {analysis.requires_human}")

    # Route by intent
    if analysis.intent == "spam":
        log.info("   🗑️  Action: Archive (spam)")
        # In production: mail.store(email_msg.id, '+FLAGS', '\\Deleted')

    elif analysis.urgency == "high" or (analysis.intent == "complaint" and analysis.requires_human):
        log.info("   🚨 Action: Slack alert (urgent complaint)")
        _send_slack_alert(email_msg, analysis)

    elif analysis.intent == "sales":
        log.info("   💼 Action: Add to CRM pipeline")
        _save_to_crm(email_msg, analysis)

    elif analysis.auto_reply_ok and AUTO_REPLY:
        log.info("   ✉️  Action: Auto-reply sent")
        log.info(f"   Draft:\n{analysis.suggested_reply[:200]}…")
        # In production: send reply via SMTP

    else:
        log.info("   📥 Action: Drafted reply for human review")
        log.info(f"   Draft:\n{analysis.suggested_reply[:200]}…")


def _send_slack_alert(email_msg: EmailMessage, analysis: EmailAnalysis):
    """Send Slack alert for urgent emails."""
    slack_token = os.getenv("SLACK_BOT_TOKEN", "")
    channel     = os.getenv("SLACK_ALERT_CHANNEL", "#urgent-emails")

    if not slack_token:
        log.info(f"   (Slack not configured — would alert {channel})")
        return

    try:
        import httpx
        httpx.post(
            "https://slack.com/api/chat.postMessage",
            headers={"Authorization": f"Bearer {slack_token}"},
            json={
                "channel": channel,
                "text": f"🚨 Urgent email from *{analysis.sender_name}*",
                "blocks": [
                    {"type": "header", "text": {"type": "plain_text", "text": "🚨 Urgent Email"}},
                    {"type": "section", "fields": [
                        {"type": "mrkdwn", "text": f"*From:*\n{email_msg.sender}"},
                        {"type": "mrkdwn", "text": f"*Urgency:*\n{analysis.urgency.upper()}"},
                        {"type": "mrkdwn", "text": f"*Subject:*\n{email_msg.subject}"},
                        {"type": "mrkdwn", "text": f"*Intent:*\n{analysis.intent}"},
                    ]},
                    {"type": "section", "text": {"type": "mrkdwn", "text": f"*Summary:*\n{analysis.summary}"}},
                ],
            },
            timeout=10,
        )
        log.info(f"   ✅ Slack alert sent to {channel}")
    except Exception as e:
        log.error(f"   Slack error: {e}")


def _save_to_crm(email_msg: EmailMessage, analysis: EmailAnalysis):
    """Save sales lead to CRM (simulated)."""
    lead = {
        "source": "email",
        "sender": email_msg.sender,
        "subject": email_msg.subject,
        "summary": analysis.summary,
        "questions": analysis.key_questions,
        "captured_at": datetime.now().isoformat(),
    }
    # In production: POST to HubSpot, Pipedrive, Salesforce API
    log.info(f"   💾 CRM lead saved: {json.dumps(lead, indent=2)}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("📧 AI Email Assistant\n")
    print(f"   OpenAI: {'configured ✅' if OPENAI_API_KEY else 'not configured (demo mode)'}")
    print(f"   IMAP:   {'configured ✅' if IMAP_USER else 'not configured (sample emails)'}")
    print(f"   Auto-reply: {AUTO_REPLY}\n")

    emails = fetch_unread_emails()
    log.info(f"Processing {len(emails)} emails…")

    results = []
    for email_msg in emails:
        analysis = analyze_email(email_msg)
        route_email(email_msg, analysis)
        results.append({
            "id": email_msg.id,
            "sender": email_msg.sender,
            "subject": email_msg.subject,
            "intent": analysis.intent if analysis else "unknown",
            "urgency": analysis.urgency if analysis else "unknown",
        })

    print(f"\n\n✅ Processed {len(results)} emails:")
    for r in results:
        print(f"  [{r['intent']:10}] [{r['urgency']:6}] {r['sender'][:30]} — {r['subject'][:40]}")


if __name__ == "__main__":
    main()
