import base64
import re
from datetime import datetime
from email.mime.text import MIMEText

from googleapiclient.discovery import build

from tools.google_auth import get_credentials


def send_memo_to_lead(
    lead_email: str,
    lead_name: str,
    event_date: str,
    event_time: str,
    headcount: int,
    options: list,
    dietary_summary: str = "",
) -> dict:
    creds = get_credentials()
    gmail = build("gmail", "v1", credentials=creds)

    options_text = ""
    for i, opt in enumerate(options, 1):
        total = (opt.get("price_per_person") or 0) * headcount
        total_str = f"~${total:,.0f} total" if total else "contact venue for pricing"
        options_text += (
            f"\n{'━'*50}\n"
            f"OPTION {i} — {opt['name']}  [{opt.get('category', '')}]\n"
            f"{'━'*50}\n"
            f"📍  {opt.get('venue', '')}  |  {opt.get('address', '')}\n"
            f"💰  ${opt.get('price_per_person', 'TBD')}/person  ({total_str})\n"
            f"✅  Dietary: {opt.get('dietary_notes', 'Contact venue')}\n"
            f"🔗  {opt.get('booking_url', 'Contact venue directly')}\n\n"
            f"{opt.get('description', '')}\n"
        )

    body = (
        f"Hi {lead_name},\n\n"
        f"Dietary responses are in! Summary: {dietary_summary or 'No major restrictions.'}\n\n"
        f"I've found three activity options for the happy hour on {event_date} at {event_time} "
        f"({headcount} people):\n"
        f"{options_text}\n"
        f"{'━'*50}\n"
        f"Reply with  Option 1,  Option 2,  or  Option 3  and I'll book it right away!\n"
        f"{'━'*50}\n\n"
        f"— Team Fun Time Agent"
    )

    msg = MIMEText(body)
    msg["to"] = lead_email
    msg["subject"] = f"[Team Fun Time] 3 Happy Hour Options for {event_date} — Your Pick Needed!"
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    result = gmail.users().messages().send(userId="me", body={"raw": raw}).execute()

    return {
        "sent": True,
        "sent_at": datetime.now().isoformat(),
        "message_id": result["id"],
    }


def check_for_reply(lead_email: str, memo_sent_at: str = None) -> dict:
    creds = get_credentials()
    gmail = build("gmail", "v1", credentials=creds)

    # Search for any reply from the lead about team fun time
    query = f"from:{lead_email} subject:Team Fun Time"
    results = gmail.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])

    if not messages:
        return {"replied": False, "choice": None}

    msg = gmail.users().messages().get(userId="me", id=messages[0]["id"], format="full").execute()

    # Extract plain-text body
    body = _extract_body(msg)

    choice = _parse_choice(body)
    return {
        "replied": True,
        "choice": choice,
        "body_preview": body[:300],
        "message_id": msg["id"],
    }


def send_team_confirmation(
    team_emails: list,
    activity_name: str,
    venue: str,
    address: str,
    date: str,
    time: str,
    duration_hours: float = 2,
    booking_confirmation: str = "",
    description: str = "",
    **_,
) -> dict:
    creds = get_credentials()
    gmail = build("gmail", "v1", credentials=creds)

    conf_line = f"\nBooking Confirmation #: {booking_confirmation}\n" if booking_confirmation else ""
    body = (
        f"Hi team! The happy hour is officially booked!\n\n"
        f"{'━'*40}\n"
        f"WHAT:   {activity_name}\n"
        f"WHERE:  {venue}\n"
        f"        {address}\n"
        f"WHEN:   {date} at {time}  (~{duration_hours:.0f} hrs)\n"
        f"{'━'*40}\n"
        f"{conf_line}\n"
        f"{description}\n\n"
        f"A calendar invite has been added to your calendar. See you there!\n\n"
        f"— Team Fun Time Agent"
    )

    sent = 0
    for email in team_emails:
        msg = MIMEText(body)
        msg["to"] = email
        msg["subject"] = f"[Team Fun Time] You're booked! {activity_name} on {date} 🎉"
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        gmail.users().messages().send(userId="me", body={"raw": raw}).execute()
        sent += 1

    return {"sent": True, "emails_sent": sent}


def _extract_body(msg: dict) -> str:
    payload = msg.get("payload", {})
    if payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
    for part in payload.get("parts", []):
        if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
    return ""


def _parse_choice(body: str) -> int | None:
    lower = body.lower()
    if "option 3" in lower or re.search(r"\boption\s*#?\s*3\b", lower):
        return 3
    if "option 2" in lower or re.search(r"\boption\s*#?\s*2\b", lower):
        return 2
    if "option 1" in lower or re.search(r"\boption\s*#?\s*1\b", lower):
        return 1
    # Fallback: bare digit at start of reply
    m = re.search(r"\b([123])\b", lower)
    return int(m.group(1)) if m else None
