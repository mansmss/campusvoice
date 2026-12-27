# CampusVoice requirements and acceptance matrix

M = mandatory. S = should ship if the mandatory path is stable. A student can read other students' visible reports. Masking hides the author field from students, not staff. A support vote is binary, with withdrawal and re-voting allowed. History is separate from moderation visibility.

For each AT use the fixtures and setup in [the verification protocol](../verification.md). Treat the last column as a test oracle for the target MVP. SC identifiers refer to the PA1 report, section 6.3. A test specification is not evidence of a pass.

| ID | Priority | Requirement | Test | PA1 | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| FR-01 | M | Register and sign in with a student role. Enforce permissions on the server. | AT-01 | SC-01 | Three roles sign in. A student status update and a moderator role change both fail without writes. |
| FR-02 | M | Create and edit a report with title, text, category and location. | AT-02 | SC-02 | One valid submission creates one Submitted row. Reject blanks and edits by non-owners or after review. |
| FR-03 | M | Browse the visible feed by category and state. | AT-03 | SC-02 | Combined filters return only matching visible reports. Clear restores the full visible set. |
| FR-04 | M | Support or withdraw support once per account. | AT-04 | SC-04 | Two simultaneous votes from one user add one row. Removal restores the original count. |
| FR-05 | M | Discuss a visible report. | AT-05 | SC-05 | A signed-in student can post 1–300 trimmed characters. Reject blank, overlong and signed-out attempts. |
| FR-06 | M | Advance one state at a time and retain history. | AT-06 | SC-03 | Three admin transitions produce three dated events. Reject skips and a fourth transition. |
| FR-07 | M | Moderate visibility and route issues to a unit. | AT-07 | SC-03 | Moderator hides and restores a report. Admin assigns a unit, changes category and posts a response. |
| FR-08 | M | Notify the author and voters of a status change. | AT-08 | SC-06 | Create one in-app alert per distinct recipient per event. An uninvolved account receives none. |
| FR-09 | M | Order cases by an explainable priority score. | AT-09 | SC-11 | Three votes, five days, equipment and urgency give 23. Age stops growing at 14 days. Ties use lower ID. |
| FR-10 | M | Suggest up to three similar open reports before submission. | AT-10 | SC-11 | Find the intended ID in the top three for ≥70% of ≥10 pairs. Exclude hidden and resolved rows. Allow override. |
| FR-11 | M | Show admin totals and audit status and role changes. | AT-11 | SC-12 | Match SQL counts by state and category, mean resolution time and one audit row per change. |
| FR-12 | M | Allow masked public display with a disclosure. | AT-12 | SC-01 | Student feed and suggestions omit masked identity and ID. Authorised staff can see it. Display a warning before posting. |
| FR-13 | S | Accept one optional JPEG or PNG up to 5 MiB. | AT-13 | SC-02 | Accept a valid small image. Reject mismatched content, corrupt files and files over the limit. |
| NFR-01 | M | Maintain testable backend services. | AT-14 | SC-07 | Measure ≥70% statement coverage of core services and pass every critical test. |
| NFR-02 | M | Keep the core flow usable on phones and desktops. | AT-15 | SC-09 | At 390 × 844 and 1280 × 800, submit, support and inspect a status without horizontal scrolling. |
| NFR-03 | M | Validate the workflow with students. | AT-16 | SC-08 | At least five testers. Four of the first five finish unaided. No unresolved critical defects. |
| NFR-04 | M | Make the assessed build reproducible. | AT-17 | SC-10 | A reviewer clones the tagged build, follows README, runs tests and finds the board. Preserve pa1. |

## Business rules

Title 1–120 characters, description 1–1000, location 1–80, all after trimming. Select one listed category. Display score and its components. Do not promise absolute anonymity. Name masking does not redact text or images. A report's author can edit only while Submitted. Staff must review any flagged content. Dashboard mean resolution time is the sum of resolved minus submitted timestamps divided by resolved rows, with an empty state when the count is zero. Distinguish role-change audit entries from status history.

## Evidence boundaries

Local logic tests partially exercise AT-02, 04–07 and 12. AT-09 and AT-10 have dedicated service tests. The browser script covers the PA2 subset of AT-15. The remaining integrated tests, including real authentication, are scheduled for the MVP. Record AT-17 after publication.
