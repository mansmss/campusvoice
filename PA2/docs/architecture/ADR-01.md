# ADR-01 · Same-origin Django service

Selected for the MVP. FR-01, FR-06, FR-12 and NFR-04 require central permissions, predictable sessions and a reproducible deployment.

Serve a React and Tailwind client with a Django REST API on one origin. Use session authentication, CSRF validation for unsafe requests including login, and explicit server permissions for role and object checks. Construct a public response without restricted identity fields. The local demo selector is only a fixture.

Django templates would reduce build tooling but constrain independent interface work. A separate token-based API would suit native clients while adding token lifecycle management. Native clients are outside PA1. Budget for same-origin deployment and integration tests. Revisit if a separate client becomes a requirement. Verify with AT-01 and AT-12. See [4] in standards.md.
