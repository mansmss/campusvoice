# Verification protocol • PA2

## SC-11 • experiment defined before execution

Use the synthetic English fixtures in poc/cases.csv (24 visible open reports) and poc/queries.csv (12 labelled variants, one intended report each). The first row is a header. Keep the files fixed, including twelve distractor reports with similar wording or context and the paraphrase in query 12. Use all 24 candidates for every query. Do not insert queries into the pool.

Baseline B0 is exact equality of normalised titles. B1 uses positive token Jaccard alone. The candidate combines title Jaccard × 0.65, same category × 0.20 and same location × 0.15. Normalise by case folding, joining wi-fi as wifi, dropping punctuation and common English function words. Require a shared title token and a score of at least 0.35. Sort by descending score then ascending report ID. Return up to three IDs. Count empty lists as misses. Never block submission.

Primary metric = queries whose target appears in the first three / 12. PA1 fixes the minimum at 70% on at least ten pairs, so at least nine hits are needed here. Also record first-place hits and ordered IDs. Compare all three methods on identical input. These are constructed examples with known labels. A threshold met here is a feasibility check only. Use a separate unseen set before adjusting weights. Do not infer user adoption or real duplicate rates.

Run python -m poc.evaluate from PA2. It reports Python version, fixture hashes and each trial. Run python -m unittest discover -v for priority, matching, visibility, vote and workflow checks. Run automated tests against a fresh process. A failure blocks the affected criterion. Keep failing output with the issue and rerun after repair.

## MVP verification gates

1. In W5–8 implement the AT matrix in docs/requirements/srs.md on a clean PostgreSQL test database and same-origin Django sessions. Use two student accounts, one moderator and one administrator. Use synthetic records. Verify failed writes leave tables unchanged. Compare notification recipients, audit events, votes and dashboard figures to SQL counts.
2. In W9 measure executed statements / executable statements in backend business services with coverage run --source=<service_package> manage.py test followed by coverage report -m. Replace the package with the actual service path. Exclude generated migrations and tests only. Require at least 70% and no failed critical scenarios. The isolated Python suite cannot establish overall MVP coverage.
3. With approval, recruit at least five student testers in W9. On the same test build each submits a masked issue, supports an existing report and locates its updated status. Alternate 390 × 844 mobile and 1280 × 800 desktop starting order. Record task success, time, help and severity without identities. Target at least four of the first five completing all tasks unaided. A privacy leak, data loss or blocked core task is critical. Fix and retest all critical defects before sign-off. No participant outcomes are claimed.
4. Assess priority with synthetic fixed inputs. Compare vote-only ordering against a tie on votes with differing urgency and age. Verify the exact formula, cap and deterministic tie break in the unit suite. A change in order demonstrates policy behavior only.

Release requires all Must tests and SC gates. Record any outstanding Should items in the handover. Distinguish a reproducible PA2 service from the integrated MVP.
