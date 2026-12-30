# SampleCover: Playwright + Python practice framework

UI and API tests for **SampleCover**, a fictional health insurance extras claims portal.
Everything runs locally. No real member data.

## Run it
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    playwright install
    pytest                           # add --headed to watch
    pytest -m smoke
    python -m app.server             # explore the app at http://127.0.0.1:8000

## Claim rules under test
| Category | Annual limit | Waiting period |
| --- | --- | --- |
| Dental | $800 | 60 days |
| Optical | $300 | 180 days |
| Physio | $500 | 60 days |

Benefit is 60% of the amount, capped at the remaining limit for the service year.
Duplicate claims, future dates and invalid amounts are rejected.

## Layout
- `app/` practice application
- `pages/` page objects
- `tests/ui`, `tests/api` tests
- `agent/` daily ticket generator and 40-ticket backlog
- `.github/workflows/` CI and the daily ticket bot

## Practising defect hunting
    DEFECT=limit pytest              # also: waiting, duplicate
    # PowerShell: $env:DEFECT="limit"; pytest

## Daily tickets
The `daily-ticket` workflow opens one GitHub issue each weekday from 4 January 2027.
To try it now: Actions > daily-ticket > Run workflow > day = 1.
Enable Issues in the repository settings. To change the start date, edit `START` in `agent/daily_ticket.py`.
