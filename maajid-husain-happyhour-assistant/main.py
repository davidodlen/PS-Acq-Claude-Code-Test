#!/usr/bin/env python3
"""
Team Fun Time Agent — entry point.

Usage:
  python main.py                   # Run / resume the agent
  python main.py --reset           # Wipe state and start over
  python main.py --config my.yaml  # Use a different config file
"""
import argparse
import os
import sys
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()


def _check_env():
    missing = [k for k in ["ANTHROPIC_API_KEY"] if not os.getenv(k)]
    if missing:
        print(f"\nError: Missing environment variables: {', '.join(missing)}")
        print("Copy .env.example to .env and fill in your API keys.\n")
        sys.exit(1)


def _load_config(path: str) -> dict:
    if not Path(path).exists():
        print(f"\nError: Config file '{path}' not found.")
        print("Edit config.yaml with your team details and try again.\n")
        sys.exit(1)
    with open(path) as f:
        return yaml.safe_load(f)


def _validate_config(cfg: dict):
    errors = []
    team = cfg.get("team", {})
    event = cfg.get("event", {})
    lead = cfg.get("fun_team_lead", {})

    if not team.get("member_emails"):
        errors.append("team.member_emails is empty")
    if not event.get("date"):
        errors.append("event.date is missing")
    if not event.get("start_time"):
        errors.append("event.start_time is missing")
    if not event.get("city"):
        errors.append("event.city is missing")
    if not lead.get("email"):
        errors.append("fun_team_lead.email is missing")

    if errors:
        print("\nConfig errors:")
        for e in errors:
            print(f"  • {e}")
        print("\nPlease fix config.yaml and try again.\n")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Team Fun Time Agent — automated team event planner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--config", default="config.yaml", help="Path to config YAML (default: config.yaml)")
    parser.add_argument("--reset", action="store_true", help="Reset agent state and start the workflow over")
    args = parser.parse_args()

    _check_env()
    config = _load_config(args.config)
    _validate_config(config)

    from agent import TeamFunTimeAgent
    agent = TeamFunTimeAgent(config, reset=args.reset)
    agent.run()


if __name__ == "__main__":
    main()
