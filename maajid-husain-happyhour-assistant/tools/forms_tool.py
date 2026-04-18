import base64
from datetime import datetime, timedelta
from email.mime.text import MIMEText

from googleapiclient.discovery import build

from tools.google_auth import get_credentials


def create_and_send_dietary_form(team_emails: list, event_date: str, deadline_days: int) -> dict:
    creds = get_credentials()
    forms_svc = build("forms", "v1", credentials=creds)
    gmail_svc = build("gmail", "v1", credentials=creds)

    event_dt = datetime.strptime(event_date, "%Y-%m-%d")
    deadline_str = (event_dt - timedelta(days=deadline_days)).strftime("%B %d, %Y")

    # Create the form shell
    form = forms_svc.forms().create(body={
        "info": {"title": "Team Happy Hour — Dietary Preferences"}
    }).execute()
    form_id = form["formId"]
    form_url = f"https://docs.google.com/forms/d/{form_id}/viewform"

    # Add questions via batchUpdate
    forms_svc.forms().batchUpdate(formId=form_id, body={"requests": [
        {
            "createItem": {
                "item": {
                    "title": "Your Full Name",
                    "questionItem": {
                        "question": {"required": True, "textQuestion": {"paragraph": False}}
                    }
                },
                "location": {"index": 0}
            }
        },
        {
            "createItem": {
                "item": {
                    "title": "Dietary Restrictions (select all that apply)",
                    "questionItem": {
                        "question": {
                            "required": False,
                            "choiceQuestion": {
                                "type": "CHECKBOX",
                                "options": [
                                    {"value": "Vegetarian"},
                                    {"value": "Vegan"},
                                    {"value": "Gluten-free"},
                                    {"value": "Nut allergy"},
                                    {"value": "Shellfish allergy"},
                                    {"value": "Dairy-free"},
                                    {"value": "Halal"},
                                    {"value": "Kosher"},
                                    {"value": "No restrictions"},
                                ]
                            }
                        }
                    }
                },
                "location": {"index": 1}
            }
        },
        {
            "createItem": {
                "item": {
                    "title": "Alcohol Preference",
                    "questionItem": {
                        "question": {
                            "required": True,
                            "choiceQuestion": {
                                "type": "RADIO",
                                "options": [
                                    {"value": "Fine with alcohol"},
                                    {"value": "Prefer non-alcoholic options"},
                                    {"value": "No preference"},
                                ]
                            }
                        }
                    }
                },
                "location": {"index": 2}
            }
        },
        {
            "createItem": {
                "item": {
                    "title": "Any other dietary needs or allergies?",
                    "questionItem": {
                        "question": {"required": False, "textQuestion": {"paragraph": True}}
                    }
                },
                "location": {"index": 3}
            }
        },
    ]}).execute()

    # Email the form link to every team member
    sent = 0
    for email in team_emails:
        body = (
            f"Hi there!\n\n"
            f"We're planning a team happy hour and want to make sure everyone's needs are covered.\n\n"
            f"Please fill out this quick form by {deadline_str}:\n{form_url}\n\n"
            f"It only takes 2 minutes. Thanks!\n\n— Team Fun Time Agent"
        )
        msg = MIMEText(body)
        msg["to"] = email
        msg["subject"] = "[Action Required] Team Happy Hour — Dietary Preferences"
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        gmail_svc.users().messages().send(userId="me", body={"raw": raw}).execute()
        sent += 1

    return {
        "form_id": form_id,
        "form_url": form_url,
        "emails_sent": sent,
        "deadline": deadline_str,
    }


def get_form_responses(form_id: str) -> dict:
    creds = get_credentials()
    forms_svc = build("forms", "v1", credentials=creds)

    # Fetch form structure to map question IDs → titles
    form = forms_svc.forms().get(formId=form_id).execute()
    question_map = {}
    for item in form.get("items", []):
        q = item.get("questionItem", {}).get("question", {})
        if q.get("questionId"):
            question_map[q["questionId"]] = item.get("title", "")

    # Fetch responses
    resp_data = forms_svc.forms().responses().list(formId=form_id).execute()
    responses = resp_data.get("responses", [])

    if not responses:
        return {"responses": [], "count": 0, "summary": "No responses yet."}

    restriction_tally: dict[str, int] = {}
    alcohol_tally: dict[str, int] = {}
    extras: list[str] = []

    for resp in responses:
        for q_id, answer in resp.get("answers", {}).items():
            title = question_map.get(q_id, "")
            values = [a["value"] for a in answer.get("textAnswers", {}).get("answers", [])]

            if "Dietary" in title:
                for v in values:
                    restriction_tally[v] = restriction_tally.get(v, 0) + 1
            elif "Alcohol" in title:
                for v in values:
                    alcohol_tally[v] = alcohol_tally.get(v, 0) + 1
            elif "other" in title.lower() or "notes" in title.lower():
                extras.extend([v for v in values if v.strip()])

    dietary_parts = [
        f"{count} {label.lower()}"
        for label, count in restriction_tally.items()
        if label != "No restrictions"
    ]
    alcohol_parts = [f"{count} prefer '{label}'" for label, count in alcohol_tally.items()]

    summary_lines = []
    if dietary_parts:
        summary_lines.append("Dietary: " + ", ".join(dietary_parts))
    else:
        summary_lines.append("Dietary: no restrictions reported")
    if alcohol_parts:
        summary_lines.append("Alcohol: " + ", ".join(alcohol_parts))
    if extras:
        summary_lines.append("Notes: " + "; ".join(extras))

    return {
        "responses": responses,
        "count": len(responses),
        "summary": " | ".join(summary_lines),
        "restriction_tally": restriction_tally,
        "alcohol_tally": alcohol_tally,
    }
