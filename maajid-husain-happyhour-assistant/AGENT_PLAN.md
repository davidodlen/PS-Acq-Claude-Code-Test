# Team Fun Time Agent — Comprehensive Plan

## Overview

The Team Fun Time Agent automates the end-to-end process of planning a team happy hour or bonding event. It collects dietary information, researches activity options, presents curated choices to a team lead, and finalizes the reservation once a decision is made.

---

## Agent Workflow

```
Step 1: Collect Dietary Restrictions (Google Form)
         ↓
Step 2: Receive Event Date & Time from User
         ↓
Step 3: Research Fun Activities Online
         ↓
Step 4: Send Memo to Fun Team Lead (3 Options)
         ↓
Step 5: Await Team Lead Reply
         ↓
Step 6: Book Reservation & Confirm with Team
```

---

## Step 1 — Collect Dietary Restrictions via Google Form

### Goal
Gather dietary restrictions and food preferences from all team members before selecting a venue or activity.

### Agent Actions
1. **Create a Google Form** using the Google Forms API with the following fields:
   - Full Name (short answer, required)
   - Email (short answer, required)
   - Dietary restrictions (checkboxes):
     - Vegetarian
     - Vegan
     - Gluten-free
     - Nut allergy
     - Shellfish allergy
     - Dairy-free
     - Halal
     - Kosher
     - Other (with open text field)
   - Alcohol preference (multiple choice):
     - Fine with alcohol
     - Prefer non-alcoholic options
     - No preference
   - Additional notes (paragraph, optional)

2. **Send the form link** via email (Gmail API) or Slack (Slack API) to all team members.
   - Subject: `[Action Required] Team Happy Hour — Dietary Preferences`
   - Body: Brief, friendly note explaining the purpose and a deadline (recommend 3 business days before activity research begins).

3. **Collect and parse responses** from the Google Sheets linked to the form.
   - Aggregate dietary restrictions into a summary (e.g., "3 vegetarians, 1 gluten-free, 2 no alcohol").
   - Store the summary for use in Steps 3 and 4.

### Inputs Required
| Input | Source |
|---|---|
| Team member email list | User provides at agent startup |
| Google Form title / branding | User provides or use default |
| Response deadline | User provides or default to 3 business days |

### Tools / APIs
- Google Forms API (create form)
- Google Sheets API (read responses)
- Gmail API or Slack API (distribute form link)

---

## Step 2 — Receive Event Date & Time

### Goal
Lock in the confirmed date and time window for the happy hour so activity research can be scoped appropriately.

### Agent Actions
1. Prompt the user (or read from a structured input):
   - **Date** of the event (e.g., `2026-05-15`)
   - **Start time** (e.g., `5:00 PM`)
   - **Duration** (e.g., `2–3 hours`)
   - **Location / city** (for venue searches)
   - **Approximate headcount**
   - **Budget per person** (optional but helpful)

2. Store all parameters for use in Steps 3–6.

### Inputs Required
| Input | Source |
|---|---|
| Date | User |
| Time & duration | User |
| City / neighborhood | User |
| Headcount | User |
| Budget per person | User (optional) |

---

## Step 3 — Research Fun Activities Online

### Goal
Find three high-quality, team-appropriate activity options that accommodate the group's dietary restrictions and logistical constraints.

### Agent Actions
1. **Web search** for team activities in the specified city matching:
   - Date availability
   - Group size
   - Budget range
   - Dietary/alcohol preferences from Step 1

2. **Activity categories to explore** (search at least 2–3 categories):

   | Category | Example Activities |
   |---|---|
   | Active / Adventure | Escape rooms, axe throwing, bowling, Top Golf, roller skating |
   | Creative | Cooking class, cocktail/mocktail making, paint & sip, pottery |
   | Food & Drink | Chef's table, wine tasting, craft brewery tour, food tour |
   | Games & Social | Trivia night, arcade bar, board game café, scavenger hunt |
   | Outdoor | Mini golf, hiking, paddleboarding, sports in a park |
   | Volunteering | Local charity event, community garden, donation drive |

3. **For each candidate activity**, collect:
   - Venue/provider name
   - Activity description (2–3 sentences)
   - Location and distance from office
   - Price per person (or group rate)
   - Whether dietary restrictions can be accommodated
   - Booking availability for the chosen date/time
   - Link to the venue's booking or info page
   - Estimated vibe (casual, energetic, relaxed, competitive, creative)

4. **Filter and rank** candidates:
   - Eliminate any that cannot accommodate the team's dietary restrictions
   - Eliminate any that are fully booked on the chosen date
   - Select the top 3 most diverse options (avoid picking 3 of the same category)

### Tools / APIs
- Web search (Tavily, Yelp Fusion API, Google Places API, or Firecrawl)
- Venue websites (for availability and pricing)

---

## Step 4 — Send Memo to Fun Team Lead

### Goal
Present the three curated options to the designated fun team lead in a clear, scannable memo so they can make a quick, informed decision.

### Agent Actions
1. **Compose the memo** (email or Slack DM) addressed to the fun team lead.
2. **Memo format:**

---

**Subject:** `[Team Fun Time] 3 Happy Hour Options for [Date] — Your Pick Needed!`

Hi [Team Lead Name],

Here's a summary of what we've put together for the team happy hour on **[Date]** at **[Time]** for **[Headcount] people** in **[City]**. Dietary summary from the team: **[e.g., 3 vegetarians, 2 no-alcohol preference]**.

Please reply with your choice (Option 1, 2, or 3) and I'll handle the reservation!

---

**Option 1 — [Activity Name]** *(Category: e.g., Creative)*
- 📍 [Venue Name], [Address]
- 💰 $[X] per person (~$[Total] total)
- 🕐 Available [Time] on [Date]
- ✅ Accommodates: [dietary notes]
- 🔗 [Booking link]
- [2–3 sentence description of the experience and why it's great for teams]

---

**Option 2 — [Activity Name]** *(Category: e.g., Active)*
- [same fields as above]

---

**Option 3 — [Activity Name]** *(Category: e.g., Food & Drink)*
- [same fields as above]

---

Just reply with **"Option 1"**, **"Option 2"**, or **"Option 3"** and I'll take it from there.

Cheers,
Team Fun Time Agent

---

3. **Send via** Gmail API or Slack API to the fun team lead's email / Slack handle.
4. **Set a follow-up reminder**: if no reply is received within 48 hours, send a gentle nudge automatically.

### Inputs Required
| Input | Source |
|---|---|
| Fun team lead name | User provides at agent startup |
| Fun team lead email / Slack handle | User provides at agent startup |
| Follow-up reminder window | Default 48 hours, user can override |

### Tools / APIs
- Gmail API or Slack API (send memo and receive reply)

---

## Step 5 — Await and Parse Team Lead Reply

### Goal
Detect when the team lead responds and extract their chosen option.

### Agent Actions
1. **Poll inbox / Slack channel** for a reply from the team lead (check every 30 minutes or use webhook/push notification).
2. **Parse the reply** to extract the chosen option:
   - Match keywords: "Option 1", "Option 2", "Option 3", or "1", "2", "3"
   - If the reply is ambiguous, send a clarifying message: *"Just to confirm — did you mean Option [X]?"*
3. **Store the selection** and proceed to Step 6.
4. If no reply after 48 hours, send one follow-up nudge. If still no reply after 72 hours, escalate to the user.

---

## Step 6 — Book the Reservation

### Goal
Secure the reservation for the chosen activity and confirm details with both the team lead and the broader team.

### Agent Actions
1. **Attempt online booking** via the venue's website or API:
   - Navigate to the booking page (using browser automation or direct API if available)
   - Select the date, time, and group size
   - Enter contact details (agent's designated contact email or the team lead's)
   - Note any deposit or payment requirements and flag to the user before completing

2. **If online booking is unavailable**, draft a reservation request email/call script:
   - Venue name and contact
   - Event date, time, and duration
   - Group size
   - Dietary accommodations needed
   - Point of contact name and email

3. **Send confirmation** to the fun team lead and all team members:
   - Activity name and venue
   - Date, time, and address
   - What to expect / what to bring
   - Any dietary accommodation confirmations from the venue

4. **Add calendar invite** (Google Calendar API) to all team members' calendars with:
   - Event title: `Team Happy Hour — [Activity Name]`
   - Location: venue address
   - Description: brief activity description + "See you there!"
   - Reminder: 24 hours before and 1 hour before

### Tools / APIs
- Browser automation (Playwright / Puppeteer) or venue booking API
- Gmail API (reservation request + team confirmation email)
- Google Calendar API (calendar invites)

---

## Agent Configuration (Required at Startup)

Before running, the user must provide the following configuration:

```yaml
team:
  member_emails:
    - alice@company.com
    - bob@company.com
    # ...
  headcount: 15

event:
  date: "2026-05-15"
  start_time: "5:00 PM"
  duration_hours: 2
  city: "San Francisco, CA"
  budget_per_person: 75  # optional

fun_team_lead:
  name: "Alice Smith"
  email: "alice@company.com"
  slack_handle: "@alice"  # optional

form:
  response_deadline_days: 3

notifications:
  follow_up_hours: 48
  escalate_after_hours: 72
```

---

## Tool & API Summary

| Tool / API | Used In | Purpose |
|---|---|---|
| Google Forms API | Step 1 | Create dietary restriction form |
| Google Sheets API | Step 1 | Read form responses |
| Gmail API | Steps 1, 4, 6 | Send emails (form, memo, confirmation) |
| Slack API | Steps 1, 4, 5 | Alternative to email for comms |
| Google Calendar API | Step 6 | Create team calendar invite |
| Web Search (Tavily / Yelp / Google Places) | Step 3 | Find activity options |
| Browser Automation (Playwright) | Step 6 | Complete online reservations |

---

## Error Handling & Edge Cases

| Scenario | Agent Response |
|---|---|
| Low form response rate (<50% by deadline) | Send reminder to non-respondents; proceed with available data |
| No activities available on chosen date | Notify user, suggest ±1 week alternatives |
| Team lead doesn't reply in 72 hours | Escalate to user with the 3 options for a manual decision |
| Venue cannot accommodate dietary needs | Flag the issue and substitute with the next-best option from research |
| Online booking unavailable | Draft a call/email script and hand off to the user |
| Budget exceeded | Surface the discrepancy before booking; ask user to confirm or adjust |

---

## Success Criteria

- [ ] 100% of team members receive the dietary form
- [ ] Activity options surfaced within 1 hour of date/time being provided
- [ ] Memo delivered to team lead within 24 hours of dietary data being collected
- [ ] Reservation confirmed within 24 hours of team lead's reply
- [ ] All team members receive calendar invite at least 1 week before the event
