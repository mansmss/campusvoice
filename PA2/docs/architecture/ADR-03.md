# ADR-03 · Advisory duplicate suggestions

Provisional for PA2. FR-10 requires an interpretable top-three suggestion before submission. FR-09 concerns queue order and uses a separate score.

Use title-token Jaccard similarity with category and location bonuses. Candidate score = 0.65 × Jaccard + 0.20 × category match + 0.15 × location match. Require a shared token and score ≥0.35. Exclude hidden and resolved reports, then break ties by smaller ID. Exact titles overlook minor edits. A title-only Jaccard baseline matched the weighted method on the 12 fixtures. Keep weights provisional and compare on unseen same-title, different-location pairs before integration. Semantic models are out of scope.

Queue priority = 2 × distinct active supporters + min(full days open, 14) + category points + 10 if urgent. Category points are 3 for Connectivity and Schedule, 2 for Facilities and Equipment, 1 for Study spaces. The demo uses fixed synthetic ages. An administrator controls urgency. A pure vote count can bury less popular urgent reports. The weights are design choices, not a learned policy. Review category bias before deployment. Test with AT-09 and AT-10.
