"""Lightweight local Linux assistant."""
import platform
from datetime import datetime

def respond(command):
    actions = {
        "help": lambda: "Commands: help, date, system, exit",
        "date": lambda: datetime.now().astimezone().isoformat(),
        "system": platform.platform,
    }
    action = actions.get(command.strip().lower())
    return action() if action else "Unknown command. Type help."

def main():
    print("Kaliki — type help or exit")
    while True:
        try:
            command = input("kaliki> ")
        except (EOFError, KeyboardInterrupt):
            break
        if command.strip().lower() == "exit":
            break
        print(respond(command))

if __name__ == "__main__":
    main()
