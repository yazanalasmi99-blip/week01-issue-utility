# System diagrams

## Use cases
```mermaid
flowchart LR
  R[Reporter] --> A([Register and log in])
  R --> B([Submit issue])
  R --> C([Search and filter])
  R --> D([Update own issue])
  R --> E([Confirm category])
  S[Assignee] --> F([Update assigned issue])
  M[Admin] --> G([Update or delete any issue])
```

## ERD
```mermaid
erDiagram
  di_users ||--o{ di_issues : reports
  di_users |o--o{ di_issues : assigned
  di_issues ||--o{ di_issue_events : has
  di_users {
    int id PK
    string username UK
    string password_hash
    string role
  }
  di_issues {
    int id PK
    string title
    string priority
    string status
    int reporter_id FK
    int assignee_id FK
    string category
    float confidence
    bool category_confirmed
    datetime created_at
  }
  di_issue_events {
    int id PK
    int issue_id FK
    string action
    datetime created_at
  }
```

## Architecture
```mermaid
flowchart LR
  B[Browser] -->|HTTPS| API[FastAPI]
  API --> DB[(PostgreSQL online, SQLite locally)]
  API --> ML[Classifier and similarity, in the same process]
```
The model runs inside the API process, so no second service is needed. The Week 01 utility (`src/`) is a separate command-line tool.
