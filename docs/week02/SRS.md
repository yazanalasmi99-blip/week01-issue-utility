# Software Requirements Specification

Revised at final delivery so the requirements match the whole system.

## Users and main workflow
- Reporter: registers, submits issues, updates their own.
- Assignee: updates issues assigned to them (assignment is set through the API).
- Admin: can change any issue.

Workflow: log in, submit an issue, confirm the suggested category, check duplicates, move it from open to in_progress to closed.
Unsuccessful actions: empty title (422), not logged in (401), editing another user's issue (403), unknown ID (404).

## Functional requirements
| ID | Requirement |
|---|---|
| FR-01 | Load JSON records, and skip invalid or duplicate IDs with a logged error |
| FR-02 | Find an issue by ID |
| FR-03 | Search by title and summarize by status |
| FR-04 | Sort by priority, then ID |
| FR-05 | Create, read, update and delete issues stored in a relational database |
| FR-06 | Register and log in |
| FR-07 | Only the reporter, assignee or admin can change an issue |
| FR-08 | Suggest a category that a person can confirm or change |
| FR-09 | Suggest up to 3 possible duplicates among open issues |

## Nonfunctional requirements
| ID | Requirement |
|---|---|
| NFR-01 | ID lookup in the utility is O(1) on average |
| NFR-02 | Titles are 1 to 200 characters; priority and status accept fixed values only |
| NFR-03 | Passwords are stored as Argon2 hashes |
| NFR-04 | Secrets and virtual environments are kept out of Git |
| NFR-05 | Data survives a redeploy |
