# System Diagrams (Week 02)

## 1. Use-Case Flow
```mermaid
flowchart TD
    Reporter[Reporter] -->|Submit Issue JSON| Validator[Validation Gate]
    Validator -->|Invalid or Duplicate| ErrorLog[Record Error and Skip]
    Validator -->|Valid| Store[Issue Store]
    Reviewer[Reviewer] -->|Search / Sort / Lookup| Store
    Reviewer -->|Update Status| Workflow[Open -> In Progress -> Closed]
```

## 2. ERD
```mermaid
erDiagram
    USER ||--o{ ISSUE : reports
    USER ||--o{ ISSUE : reviews
    ISSUE ||--o{ ISSUE_EVENT : logs
    USER {
        int id PK
        string username
        string role
    }
    ISSUE {
        int id PK
        string title
        string priority
        string status
    }
```

## 3. Architecture
```mermaid
flowchart LR
    Browser[Browser] -->|HTTPS / JSON| API[Backend API]
    CLI[src/main.py] --> Processor[IssueProcessor]
    API --> Processor
    Processor --> DB[(Database)]
```
