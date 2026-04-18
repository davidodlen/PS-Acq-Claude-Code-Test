import json

import anthropic
from colorama import Fore, Style, init

from tools.state_manager import StateManager

init(autoreset=True)

_SYSTEM_PROMPT = """You are the Team Fun Time Agent — an autonomous event planner that manages the full lifecycle of organizing team happy hours and bonding events.

## Workflow Steps (in order)

1. **START → AWAITING_RESPONSES**
   Call `create_and_send_dietary_form` with the team's emails, event date, and deadline_days.
   This creates a Google Form and emails the link to everyone.

2. **AWAITING_RESPONSES → RESEARCHED**
   Call `get_form_responses` with the stored form_id.
   If response count ≥ 50% of team size (or deadline has passed), proceed.
   Otherwise report how many responses are in and wait.

3. **RESEARCHED → MEMO_SENT**
   Use `web_search` to research real team activity venues in the city. Run multiple searches:
   - "[city] team happy hour private group booking [month year]"
   - "[city] unique corporate team building activities group [headcount]"
   - "[city] cooking class / escape room / trivia night / cocktail class group booking"
   Compile exactly 3 options from DIFFERENT categories (Active/Adventure, Creative, Food & Drink,
   Games & Social) with real venue names, prices, addresses, and booking URLs.
   Then call `send_memo_to_lead` with those 3 structured options.

4. **MEMO_SENT → AWAITING_LEAD_REPLY**
   State is already updated. On the next run, call `check_for_lead_reply`.

5. **AWAITING_LEAD_REPLY → BOOKED**
   If the lead has replied and choice is set, call `book_reservation` with the matching option.

6. **BOOKED → COMPLETE**
   Call `send_team_confirmation` with all team emails and event details.
   A Google Calendar invite is automatically created for everyone.

## Rules
- Always call `get_current_state` first on every run to see where you are.
- Move through steps automatically — never stop mid-workflow unless waiting for an external reply.
- When waiting for external input (form responses, lead reply), explain clearly what you are waiting for and stop gracefully.
- Always keep the 3 options from diverse categories. Never suggest 3 bars or 3 restaurants.
- Prefer non-alcoholic-friendly venues when the team signals that preference.
- If a tool returns an error, report it clearly and suggest what the user should check.
"""

_TOOLS = [
    {
        "name": "get_current_state",
        "description": "Returns the full current agent state including workflow step and all stored data.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "update_state",
        "description": "Persists key-value updates to agent state.",
        "input_schema": {
            "type": "object",
            "properties": {
                "updates": {"type": "object", "description": "Key-value pairs to store in state"}
            },
            "required": ["updates"],
        },
    },
    {
        "name": "create_and_send_dietary_form",
        "description": "Creates a Google Form for dietary restrictions and emails it to all team members.",
        "input_schema": {
            "type": "object",
            "properties": {
                "team_emails": {"type": "array", "items": {"type": "string"}},
                "event_date": {"type": "string", "description": "YYYY-MM-DD"},
                "deadline_days": {"type": "integer", "description": "Days before event that responses are due"},
            },
            "required": ["team_emails", "event_date", "deadline_days"],
        },
    },
    {
        "name": "get_form_responses",
        "description": "Fetches and aggregates dietary restriction responses from the Google Form.",
        "input_schema": {
            "type": "object",
            "properties": {"form_id": {"type": "string"}},
            "required": ["form_id"],
        },
    },
    {
        "type": "web_search_20250305",
        "name": "web_search",
    },
    {
        "name": "send_memo_to_lead",
        "description": "Sends a formatted decision memo to the fun team lead with 3 activity options to choose from.",
        "input_schema": {
            "type": "object",
            "properties": {
                "lead_email": {"type": "string"},
                "lead_name": {"type": "string"},
                "event_date": {"type": "string"},
                "event_time": {"type": "string"},
                "headcount": {"type": "integer"},
                "dietary_summary": {"type": "string"},
                "options": {
                    "type": "array",
                    "description": "Exactly 3 activity option objects",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "category": {"type": "string"},
                            "venue": {"type": "string"},
                            "address": {"type": "string"},
                            "price_per_person": {"type": "number"},
                            "description": {"type": "string"},
                            "booking_url": {"type": "string"},
                            "dietary_notes": {"type": "string"},
                        },
                    },
                },
            },
            "required": ["lead_email", "lead_name", "event_date", "event_time", "headcount", "options"],
        },
    },
    {
        "name": "check_for_lead_reply",
        "description": "Checks Gmail for a reply from the fun team lead with their activity choice.",
        "input_schema": {
            "type": "object",
            "properties": {
                "lead_email": {"type": "string"},
                "memo_sent_at": {"type": "string", "description": "ISO timestamp when memo was sent"},
            },
            "required": ["lead_email"],
        },
    },
    {
        "name": "book_reservation",
        "description": (
            "Initiates the reservation for the chosen activity by opening the booking URL in the browser "
            "and sending a reservation summary email to the contact."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "option": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "venue": {"type": "string"},
                        "address": {"type": "string"},
                        "booking_url": {"type": "string"},
                        "dietary_notes": {"type": "string"},
                    },
                },
                "event_date": {"type": "string"},
                "event_time": {"type": "string"},
                "headcount": {"type": "integer"},
                "contact_email": {"type": "string"},
                "contact_name": {"type": "string"},
            },
            "required": ["option", "event_date", "event_time", "headcount", "contact_email"],
        },
    },
    {
        "name": "send_team_confirmation",
        "description": "Emails all team members with event details and creates a Google Calendar invite for everyone.",
        "input_schema": {
            "type": "object",
            "properties": {
                "team_emails": {"type": "array", "items": {"type": "string"}},
                "activity_name": {"type": "string"},
                "venue": {"type": "string"},
                "address": {"type": "string"},
                "date": {"type": "string"},
                "time": {"type": "string"},
                "duration_hours": {"type": "number"},
                "booking_confirmation": {"type": "string"},
                "description": {"type": "string"},
            },
            "required": ["team_emails", "activity_name", "venue", "address", "date", "time"],
        },
    },
]


class TeamFunTimeAgent:
    def __init__(self, config: dict, reset: bool = False):
        self.config = config
        self.client = anthropic.Anthropic()
        self.state = StateManager("state.json")
        if reset:
            self.state.reset()

    def _dispatch(self, name: str, inp: dict) -> str:
        print(f"  {Fore.CYAN}⚙  {name}{Style.RESET_ALL}")
        try:
            if name == "get_current_state":
                return json.dumps(self.state.get_all())

            if name == "update_state":
                self.state.update(inp["updates"])
                return json.dumps({"ok": True})

            if name == "create_and_send_dietary_form":
                from tools.forms_tool import create_and_send_dietary_form
                result = create_and_send_dietary_form(**inp)
                if result.get("form_id"):
                    self.state.update({
                        "form_id": result["form_id"],
                        "form_url": result["form_url"],
                        "step": "AWAITING_RESPONSES",
                    })
                return json.dumps(result)

            if name == "get_form_responses":
                from tools.forms_tool import get_form_responses
                result = get_form_responses(**inp)
                if result.get("count", 0) > 0:
                    self.state.update({
                        "dietary_summary": result["summary"],
                        "response_count": result["count"],
                    })
                return json.dumps(result)

            if name == "send_memo_to_lead":
                from tools.gmail_tool import send_memo_to_lead
                result = send_memo_to_lead(**inp)
                if result.get("sent"):
                    self.state.update({
                        "memo_sent_at": result["sent_at"],
                        "options": inp["options"],
                        "step": "AWAITING_LEAD_REPLY",
                    })
                return json.dumps(result)

            if name == "check_for_lead_reply":
                from tools.gmail_tool import check_for_reply
                result = check_for_reply(**inp)
                if result.get("replied") and result.get("choice"):
                    self.state.update({"lead_choice": result["choice"], "step": "BOOKING"})
                return json.dumps(result)

            if name == "book_reservation":
                from tools.booking_tool import book_reservation
                result = book_reservation(**inp)
                if result.get("confirmed"):
                    self.state.update({"booking_result": result, "step": "BOOKED"})
                return json.dumps(result)

            if name == "send_team_confirmation":
                from tools.gmail_tool import send_team_confirmation
                from tools.calendar_tool import create_calendar_event
                email_result = send_team_confirmation(**inp)
                try:
                    cal_result = create_calendar_event(**inp)
                except Exception as e:
                    cal_result = {"error": str(e)}
                self.state.update({"step": "COMPLETE"})
                return json.dumps({"email": email_result, "calendar": cal_result})

            return json.dumps({"error": f"Unknown tool: {name}"})

        except Exception as e:
            return json.dumps({"error": str(e), "tool": name})

    def run(self):
        print(f"\n{Fore.GREEN}{'━' * 55}")
        print("  Team Fun Time Agent")
        print(f"{'━' * 55}{Style.RESET_ALL}\n")

        state = self.state.get_all()
        step = state.get("step", "START")
        print(f"Current step: {Fore.YELLOW}{step}{Style.RESET_ALL}\n")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Current agent state:\n{json.dumps(state, indent=2)}\n\n"
                    f"Configuration:\n{json.dumps(self.config, indent=2)}\n\n"
                    "Check the current state and continue the workflow from where we left off. "
                    "If step is START, begin with the dietary restriction form. "
                    "Proceed through steps automatically when you have enough data. "
                    "Stop and explain if you are waiting for external input (form responses, lead reply)."
                ),
            }
        ]

        while True:
            print(f"{Fore.BLUE}Thinking…{Style.RESET_ALL}")

            response = self.client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=4096,
                system=[
                    {
                        "type": "text",
                        "text": _SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                tools=_TOOLS,
                messages=messages,
            )

            for block in response.content:
                if hasattr(block, "text") and block.text:
                    print(f"\n{block.text}\n")

            if response.stop_reason == "end_turn":
                print(
                    f"{Fore.GREEN}Run complete.{Style.RESET_ALL} "
                    "Re-run 'python main.py' to check for replies or continue.\n"
                )
                break

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    # web_search is executed server-side; skip manual dispatch
                    if block.type == "tool_use" and block.name != "web_search":
                        out = self._dispatch(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": out,
                        })
                messages.append({"role": "assistant", "content": response.content})
                if tool_results:
                    messages.append({"role": "user", "content": tool_results})
            else:
                break
