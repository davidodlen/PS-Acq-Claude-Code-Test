import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/forms.body",
    "https://www.googleapis.com/auth/forms.responses.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar",
]

_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
_TOKEN_FILE = "token.json"


def get_credentials() -> Credentials:
    creds = None

    if Path(_TOKEN_FILE).exists():
        creds = Credentials.from_authorized_user_file(_TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not Path(_CREDENTIALS_FILE).exists():
                raise FileNotFoundError(
                    f"\nGoogle credentials file not found: '{_CREDENTIALS_FILE}'\n"
                    "Steps to fix:\n"
                    "  1. Go to https://console.cloud.google.com\n"
                    "  2. Create a project and enable: Gmail API, Google Forms API, Google Calendar API\n"
                    "  3. Create OAuth 2.0 Desktop credentials\n"
                    "  4. Download and save as 'credentials.json' in this directory\n"
                )
            flow = InstalledAppFlow.from_client_secrets_file(_CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(_TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return creds
