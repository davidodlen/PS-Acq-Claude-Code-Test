from datetime import datetime, timedelta

from googleapiclient.discovery import build

from tools.google_auth import get_credentials

# Attempt to parse several common time formats
_TIME_FORMATS = ["%I:%M %p", "%I:%M%p", "%H:%M", "%I %p"]


def _parse_datetime(date: str, time: str) -> datetime:
    for fmt in _TIME_FORMATS:
        try:
            return datetime.strptime(f"{date} {time.strip()}", f"%Y-%m-%d {fmt}")
        except ValueError:
            continue
    raise ValueError(f"Cannot parse time '{time}'. Use formats like '5:00 PM' or '17:00'.")


def create_calendar_event(
    team_emails: list,
    activity_name: str,
    venue: str,
    address: str,
    date: str,
    time: str,
    duration_hours: float = 2,
    description: str = "",
    **_,
) -> dict:
    creds = get_credentials()
    cal = build("calendar", "v3", credentials=creds)

    start_dt = _parse_datetime(date, time)
    end_dt = start_dt + timedelta(hours=duration_hours)

    event_description = description or f"Team happy hour at {venue}. See you there!"

    event = {
        "summary": f"Team Happy Hour — {activity_name}",
        "location": f"{venue}, {address}",
        "description": event_description,
        "start": {"dateTime": start_dt.isoformat(), "timeZone": "America/Los_Angeles"},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": "America/Los_Angeles"},
        "attendees": [{"email": e} for e in team_emails],
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "email", "minutes": 24 * 60},
                {"method": "popup", "minutes": 60},
            ],
        },
    }

    created = cal.events().insert(
        calendarId="primary",
        body=event,
        sendUpdates="all",
    ).execute()

    return {
        "created": True,
        "event_id": created["id"],
        "event_link": created.get("htmlLink"),
    }
