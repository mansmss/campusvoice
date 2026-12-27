# Task board · PA2 review

Assignments follow PA1. Each lead owns the listed check or next change. Rows describe planned responsibility, not a statement of completed individual work. Update this board with real PRs and review links when work is accepted.

## Ready for team review

| ID | Priority | Owner | Check | Evidence |
| --- | --- | --- | --- | --- |
| T01 | P0 | Alikhan | Review score rules and database constraints | [Service](../../poc/core.py), [schema](../architecture/data.png) |
| T02 | P0 | Shyngys | Confirm form behavior and mobile controls | [Screens](../ux/README.md) |
| T03 | P0 | Mansur | Reproduce tests, verify SC traceability and prepare questions | [Protocol](../verification.md), [checks](../../evidence/tests.txt) |

## Planned

| ID | Priority | Owner | Week | Depends on | Acceptance |
| --- | --- | --- | --- | --- | --- |
| T04 | P0 | Alikhan | 5 | T01 | B01, role denials and masking |
| T05 | P0 | Shyngys | 5–6 | T02, T04 | B02, submitted item visible with filters |
| T06 | P0 | Alikhan | 6 | T04 | B03, unique support and discussion |
| T07 | P0 | Alikhan | 7 | T05, T06 | B04, B05, workflow and ranking service |
| T08 | P1 | Shyngys | 8 | T07 | B06, status and dashboard views agree with API |
| T09 | P2 | Alikhan | 8 | T05 | B08, safe image handling |
| T10 | P0 | Mansur | 5–9 | T03, T07, T08 for final run | B07, tests, coverage and approved student check |
| T11 | P0 | Mansur | 10 | T10 | Regression evidence, user guide and final demonstration |

## Completed after review

No individual completion or supervisor approval is claimed. Attach the actual commit, author, reviewer and test result when moving a card here.
