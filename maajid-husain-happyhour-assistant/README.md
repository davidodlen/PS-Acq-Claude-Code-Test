# Team Fun Time Agent

An AI agent that automates the full lifecycle of organizing team happy hours and bonding events — from collecting dietary restrictions to booking the final venue.

## What It Does

1. **Sends a Google Form** to all team members collecting dietary restrictions and alcohol preferences
2. **Aggregates responses** and waits until enough of the team has replied
3. **Researches real venues** in your city using web search, across different activity categories (food & drink, creative, active, games)
4. **Emails a decision memo** to the fun team lead with 3 curated options — name, price, address, and booking link
5. **Detects the lead's reply** and initiates the reservation
6. **Confirms the event** by emailing the whole team and creating a Google Calendar invite for everyone

The agent is resumable — re-run it at any time and it picks up exactly where it left off.

---

## Prerequisites

- Python 3.10+
- An [Anthropic API key](https://console.anthropic.com)
- A Google account with access to Gmail, Google Forms, and Google Calendar

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/YOUR-ORG/YOUR-REPO.git
cd YOUR-REPO
```

### 2. Install dependencies

```bash
pip3 install -r requirements.txt
```

### 3. Set up your Anthropic API key

```bash
cp .env.example .env
```

Open `.env` and paste your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Set up Google OAuth2 credentials (one-time)

1. Go to [console.cloud.google.com](https://console.cloud.google.com) and create a new project
2. Enable these three APIs:
   - Gmail API
   - Google Forms API
   - Google Calendar API
3. Go to **Credentials → Create Credentials → OAuth 2.0 Client ID**
4. Choose **Desktop app**, then download the JSON file
5. Save it as `credentials.json` in the project root

> The first time you run the agent, a browser window will open asking you to authorize access. After approving, a `token.json` file is saved locally and future runs won't need re-authorization.

### 5. Configure your event

Edit `config.yaml` with your team's details:

```yaml
team:
  member_emails:
    - alice@yourcompany.com
    - bob@yourcompany.com
  headcount: 2

event:
  date: "2026-05-15"       # YYYY-MM-DD
  start_time: "5:00 PM"
  duration_hours: 2
  city: "San Francisco, CA"
  budget_per_person: 75

fun_team_lead:
  name: "Alice Smith"
  email: "alice@yourcompany.com"

form:
  response_deadline_days: 5
```

---

## Running the Agent

```bash
python3 main.py
```

The agent will print its current step and progress to the terminal. When it's waiting for external input (form responses or the lead's reply), it explains what it's waiting for and exits cleanly.

**To check for updates** (e.g. new form responses or a lead reply), just re-run:

```bash
python3 main.py
```

**To start over from scratch:**

```bash
python3 main.py --reset
```

**To use a different config file:**

```bash
python3 main.py --config myevent.yaml
```

---

## Workflow States

| State | Description |
|---|---|
| `START` | Initial state — form hasn't been sent yet |
| `AWAITING_RESPONSES` | Form sent, waiting for team replies |
| `RESEARCHED` | Enough responses collected, venue research done |
| `AWAITING_LEAD_REPLY` | Decision memo sent, waiting for lead to reply |
| `BOOKING` | Lead replied — initiating reservation |
| `BOOKED` | Reservation confirmed |
| `COMPLETE` | Team notified, calendar invites sent |

---

## Files to Never Commit

These are gitignored automatically:

| File | Why |
|---|---|
| `.env` | Contains your API key |
| `credentials.json` | Google OAuth2 secret |
| `token.json` | Your authorized Google session |
| `state.json` | Runtime workflow state |

---

## Troubleshooting

**`Missing environment variables: ANTHROPIC_API_KEY`**
→ Make sure you copied `.env.example` to `.env` and filled in your key.

**`credentials.json not found`**
→ Follow Step 4 above to download your Google OAuth2 credentials.

**Agent stops at `AWAITING_RESPONSES`**
→ Not enough team members have filled out the form yet. Re-run once more responses come in.

**Agent stops at `AWAITING_LEAD_REPLY`**
→ The fun team lead hasn't replied to the memo email yet. Their reply just needs to mention "Option 1", "Option 2", or "Option 3".
