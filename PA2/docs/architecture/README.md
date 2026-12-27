# Architecture views

Each source uses Graphviz DOT. Edit the DOT file, then render its PNG with Graphviz, for example `dot -Tpng -Gdpi=210 context.dot -o context.png`. The diagrams describe the intended MVP. The working PA2 subset uses run.py and poc/demo.py as adapters.

| View | Concern and elements | Alternative and implementation link |
| --- | --- | --- |
| [Context](context.png) · [source](context.dot) | Students share issues, moderators control visibility, administrators route work. | An AITU sign-on integration is outside the agreed boundary. PEOPLE in poc/demo.py represents the actors. |
| [Use cases](use-cases.png) · [source](use-cases.dot) | Show who may submit, discuss, follow, moderate and manage. All actors start signed in. FR-12 and FR-13 extend submission. | A single staff role would combine responsibilities. Demo.act separates actions. |
| [Components](components.png) · [source](components.dot) | The same-origin client calls the API. The service coordinates ranking, writes and events. | Separate network services would add deployment work. Reuse poc/core.py in Django. |
| [Data](data.png) · [source](data.dot) | Principal relationships. User and Report form a many-to-many relation through Vote. A report has one category and zero or one assigned department. | JSON vote arrays complicate uniqueness. The demo set becomes a unique PostgreSQL pair. |
| [Lifecycle](status.png) · [source](status.dot) | Admin advances one state per action. Hidden is a separate moderation flag. | Arbitrary jumps lose review evidence. STATES and the advance branch implement the order. |
| [Deployment](deployment.png) · [source](deployment.dot) | Planned nodes: browser, web server, application server, database and attachment storage on one origin. | Separate client hosting would require cross-origin authentication. See ADR-01. |
| [Sequence](sequence.png) · [source](sequence.dot) | Duplicate suggestion followed by submission. Suggestions never block posting. | Blocking on a match risks rejecting a distinct issue. Demo.act ops `match` and `create`; poc/core.py rank. |

Render the sequence diagram with `neato -n2 -Tpng -Gdpi=150 sequence.dot -o sequence.png`, because its positions are fixed.

## Relational design notes

All entities have primary keys. Report stores author, category, optional department, title, details, location, visibility, masked display, urgency, created time and current state. Vote references user and report with a unique pair. Comment stores author, report, body and timestamp. StatusEvent stores report, actor, old and new status, response and time. Notification references recipient and event with a unique pair. AuditEvent has actor, timestamp, operation and optional report or target user. An optional attachment references a report and a validated object key. Index visible reports by category and state. Store a transition, its history, audit record and notifications in a single transaction.

## Target same-origin REST contract

| Endpoint | Caller and expected behavior |
| --- | --- |
| POST /api/reports/similar | Student sends title, category and location. Return 200 with at most three public summaries. No writes. |
| GET /api/reports?category=Connectivity | Authenticated viewer receives permitted fields and visible results only. |
| POST /api/reports | Student sends title, details, location, category and masked. Return 201 with ID and Submitted or 400 on validation error. |
| PUT or DELETE /api/reports/{id}/vote | Derive voter from session. Return updated count, repeated writes are idempotent. |
| POST /api/reports/{id}/comments | Student posts text. Return 201 or 400 for invalid content. |
| PATCH /api/reports/{id}/visibility | Moderator sets hidden. Students receive 403. |
| POST /api/reports/{id}/transitions | Admin sends expected state and next state. A stale transition returns 409. |
| GET /api/notifications | Return the current account's alerts only. |
| GET /api/dashboard | Admin receives status and category counts and mean resolution time. |

In the demo, `advance` accepts an optional `expected` state and returns 409 when it is stale; a missing or hidden report returns 404. Status history is kept in memory only. `match` also returns the shared title words, and every report returns its priority breakdown.

The PA2 transport is POST /demo with JSON fields actor, op and action parameters. For example, {"actor":"Student A","op":"match","title":"Library wifi drops every hour","category":"Connectivity","location":"Library"} returns IDs 1, 13, 14. The target API will derive roles from a server session.
