"""Print today's practice ticket as Markdown. Weekends and finished plans print nothing."""
import argparse
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

START = date(2027, 1, 4)  # first Monday of the plan: change to restart
BACKLOG = Path(__file__).with_name("backlog.json")


def ticket_number(today: date):
    """1-based count of weekdays since START, or None on weekends and before START."""
    if today < START or today.weekday() >= 5:
        return None
    days = (today - START).days
    return sum((START + timedelta(i)).weekday() < 5 for i in range(days + 1))


def render(number: int, ticket: dict) -> str:
    return f"""# QA-{number:03d} [{ticket['type']}] {ticket['title']}

**Task**
{ticket['task']}

**Python focus:** {ticket['python']}

**Interview question of the day:** {ticket['question']}

**Definition of done**
- [ ] Work committed on a branch and merged through a pull request
- [ ] `pytest` passes (or the failure is a reported defect)
- [ ] Comment below: what you did, what blocked you, what you would tell a stand-up
- [ ] Answer the interview question in your own words
"""


def main():
    backlog = json.loads(BACKLOG.read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, choices=range(1, len(backlog) + 1), metavar="1-40")
    args = parser.parse_args()
    number = args.day or ticket_number(datetime.now(ZoneInfo("Australia/Sydney")).date())
    if number and number <= len(backlog):
        print(render(number, backlog[number - 1]), end="")


if __name__ == "__main__":
    main()
