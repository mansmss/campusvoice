# ADR-02 · Transactional reporting

Selected for the MVP. FR-04, FR-06, FR-08 and FR-11 depend on vote uniqueness and consistent status evidence.

Use PostgreSQL with a unique user/report pair. An administrator transition checks the previous state inside a transaction, records a history row, writes the audit record and creates recipient alerts. A stale request must fail without partial writes.

An application-only pre-check is simple but two requests can observe the same prior state. Embedded vote arrays reduce joins but complicate uniqueness and reporting. The relational design requires migrations and concurrency tests. Use AT-04, AT-06, AT-08 and AT-11 before accepting the integrated system. The in-memory demonstration cannot validate concurrent database writes. See [5] in standards.md.
