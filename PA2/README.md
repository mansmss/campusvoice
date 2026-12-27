# CampusVoice · PA2

Astana IT University · SE-2410 · Project plan, requirements and design

Students can look for an existing campus issue before submitting another one. The main PA2 experiment asks whether a rule-based matcher can put the intended report in the first three results. The local web demo also shows how a vote, age, category and urgency affect queue order.

## Quick start

Extract the archive. Open a terminal in the PA2 directory containing run.py. Use Python 3.10 or later with the standard library. On Windows use py instead of python or double-click start-windows.bat.

```sh
python run.py
```

Open http://127.0.0.1:8000 and stop the process with Ctrl+C. The server listens locally. All 24 example reports and demo accounts are synthetic. Changes are in memory and reset on restart. Role selection simulates a user and grants access to demonstration controls. Do not expose this server publicly or enter personal data.

1. As Student A click New report. Enter “Library wifi drops every hour”, Connectivity and Library. Open #1, support it and check the two-point increase. Remove the vote.
2. Open New report again. Complete a description, enable name masking and submit. Check the public label. A suggestion never blocks submission.
3. As Moderator hide the new report. Check it disappears for students. Restore it, then select Administrator and advance it through the four states. Check the status counts and urgency bonus.

## Reproduce the evidence

```sh
python -m unittest discover -v
python -m poc.evaluate
```

Expected on the included fixtures: 18 passing tests and 11/12 weighted top-three hits. See [raw rankings](evidence/ranking.txt), [unit output](evidence/tests.txt) and [protocol](docs/verification.md). For optional UI checks install Playwright in a separate virtual environment with python -m pip install playwright and python -m playwright install chromium. Run python browser_check.py. Set CHROME_BIN to use an existing Chromium executable. The script replaces the six PNG captures in docs/ux. Results are in [browser.txt](evidence/browser.txt).

## What is in this package

- [Requirements and test IDs](docs/requirements/srs.md), [backlog](docs/requirements/backlog.md), [standards and sources](docs/standards.md)
- [Views and data model](docs/architecture/README.md), [decision 1](docs/architecture/ADR-01.md), [decision 2](docs/architecture/ADR-02.md), [decision 3](docs/architecture/ADR-03.md), [user flows](docs/ux/README.md)
- [Task board](docs/planning/board.md), [estimates](docs/planning/plan.md), [risks](docs/planning/risks.md), [supervisor review](docs/feedback.md), [AI disclosure](docs/ai-log.md)
- [Python scoring service](poc/core.py), [demo workflows](poc/demo.py), [browser client](poc/web/index.html), [test suite](test_poc.py)

The planned MVP uses React, Tailwind CSS, Django REST Framework and PostgreSQL. The runnable proof of concept deliberately isolates the matching logic in plain Python. It uses a small HTML client, selectable roles and synthetic records. It does not implement registration, production permissions, file storage, durable history, alerts, department assignment, production analytics or persistent audit entries.

## Repository handover

Copy this PA2 folder into a fresh clone of the existing team repository. Preserve the earlier files and pa1 tag. Review changes on a branch, link real work to the board and merge after team review. Re-run the two commands from a fresh checkout before marking the accepted commit with the annotated pa2 tag. Never move a submitted tag. Check instructor, supervisor and committee access. One team member submits the Word report, repository URL and tag in Moodle.
