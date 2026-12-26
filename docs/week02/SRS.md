# Software Requirements Specification (SRS) — Week 02

## 1. Functional Requirements
- FR-01: Load issue records from JSON, trim whitespace, normalize priority/status, and skip invalid or duplicate IDs with logged errors.
- FR-02: Retrieve an issue by ID using an indexed dictionary (by_id).
- FR-03: Search issues by case-insensitive title keyword and summarize counts by status.
- FR-04: Sort issues by priority rank (high > medium > low) and secondary ID.
- FR-05: Planned API endpoints and relational persistence for multi-user workflows.

## 2. Non-Functional Requirements
- NFR-01: find_by_id averages O(1) time complexity; sample batch processing completes in under 2 seconds locally.
- NFR-02: Reject non-positive/boolean IDs, duplicate IDs, empty titles, and invalid priority/status values without crashing.
- NFR-03: Maintain clear separation between models, processor logic, CLI entry point, and docs (Python 3.9+).
- NFR-04: Keep credentials, private data, and virtual environments out of Git.
