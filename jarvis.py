"""Lightweight local Linux assistant."""
import argparse
import json
import platform
import sys
from datetime import datetime

from diagnostics import render, snapshot


def respond(command):
    actions = {
        "help": lambda: "Commands: help, date, system, status, exit",
        "date": lambda: datetime.now().astimezone().isoformat(),
        "system": platform.platform,
        "status": lambda: render(snapshot()),
    }
    action = actions.get(command.strip().lower())
    return action() if action else "Unknown command. Type help."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", choices=["help", "date", "system", "status"])
    parser.add_argument("--json", action="store_true", help="machine-readable status snapshot")
    args = parser.parse_args()
    if args.json and args.command != "status":
        parser.error("--json requires the status command")
    if args.command:
        print(json.dumps(snapshot(), indent=2) if args.json else respond(args.command))
        return 0

    print("Kaliki — type help or exit")
    while True:
        try:
            command = input("kaliki> ")
        except (EOFError, KeyboardInterrupt):
            break
        if command.strip().lower() == "exit":
            break
        print(respond(command))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except OSError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
