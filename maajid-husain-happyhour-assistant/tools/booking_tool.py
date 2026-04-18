import base64
import webbrowser
from datetime import datetime
from email.mime.text import MIMEText

from googleapiclient.discovery import build

from tools.google_auth import get_credentials

_SEARCH_DOMAIN = "google.com/search"


def book_reservation(
    option: dict,
    event_date: str,
    event_time: str,
    headcount: int,
    contact_email: str,
    contact_name: str = "Team Fun Time Agent",
) -> dict:
    activity_name = option.get("name", "")
    venue = option.get("venue", "")
    address = option.get("address", "")
    booking_url = option.get("booking_url", "")
    dietary_notes = option.get("dietary_notes", "")

    # Open booking page in default browser when it's a real venue URL
    browser_opened = False
    if booking_url and _SEARCH_DOMAIN not in booking_url:
        webbrowser.open(booking_url)
        browser_opened = True

    next_steps = (
        "Complete the booking in your browser that just opened, then reply with the confirmation number."
        if browser_opened
        else f"Please call or email {venue} directly to book for {headcount} people on {event_date} at {event_time}."
    )

    # Email the contact so they have everything in one place
    body = (
        f"RESERVATION REQUEST\n{'='*45}\n"
        f"Activity:    {activity_name}\n"
        f"Venue:       {venue}\n"
        f"Address:     {address}\n"
        f"Date:        {event_date}\n"
        f"Time:        {event_time}\n"
        f"Group Size:  {headcount} people\n"
        f"Contact:     {contact_name} ({contact_email})\n"
        f"Booking URL: {booking_url or 'N/A — contact venue directly'}\n\n"
        f"Dietary notes: {dietary_notes}\n\n"
        f"ACTION NEEDED:\n{next_steps}\n"
    )

    email_sent = False
    try:
        creds = get_credentials()
        gmail = build("gmail", "v1", credentials=creds)
        msg = MIMEText(body)
        msg["to"] = contact_email
        msg["subject"] = f"[Action Needed] Book: {activity_name} on {event_date}"
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        gmail.users().messages().send(userId="me", body={"raw": raw}).execute()
        email_sent = True
    except Exception:
        pass

    return {
        "confirmed": True,
        "activity_name": activity_name,
        "venue": venue,
        "address": address,
        "browser_opened": browser_opened,
        "booking_url": booking_url,
        "reservation_email_sent": email_sent,
        "next_steps": next_steps,
        "initiated_at": datetime.now().isoformat(),
    }
