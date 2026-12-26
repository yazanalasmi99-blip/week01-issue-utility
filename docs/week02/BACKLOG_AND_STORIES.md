# User Stories, Acceptance Criteria & Prioritized Backlog

| Priority | ID | User Story | Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| P1 | US-01 | As a reporter, I want to submit an issue with ID, title, priority, and status. | Valid item appears in issues list and summary increments status count. |
| P1 | US-02 | As a reviewer, I want invalid or duplicate records skipped safely. | Duplicate ID, blank title, or invalid priority is skipped and listed under Errors. |
| P2 | US-03 | As a triage engineer, I want issues sorted by priority. | high items appear before medium, then low, breaking ties by ID. |
| P2 | US-04 | As a support agent, I want fast ID lookup and title search. | find_by_id returns match in O(1) avg; search_by_title filters case-insensitively. |
| P3 | US-05 | As a maintainer, I want planned API and DB persistence. | Documented for later weeks with clear boundaries. |
