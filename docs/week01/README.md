# Week 01: Sample output

Input: [sample_data/issues.json](../../sample_data/issues.json) (valid records, a duplicate ID, an empty title and an invalid priority).

Command: `python3 -m src.main`

```
=== SUMMARY ===
Valid issues: 2
Invalid/skipped records: 3
By status: {'closed': 0, 'in_progress': 1, 'open': 1}
Errors:
  - Record #2: duplicate id '1'.
  - Record #3: title is required.
  - Record #4: invalid priority 'urgent'.

=== SORTED BY PRIORITY ===
[1] Fix login bug | high | open
[2] Add export CSV | medium | in_progress

=== SEARCH 'login' ===
[1] Fix login bug

=== LOOKUP ID 2 ===
Issue(id=2, title='Add export CSV', priority='medium', status='in_progress')
```

Empty list input:
```
Valid issues: 0
Invalid/skipped records: 0
By status: {'closed': 0, 'in_progress': 0, 'open': 0}
```
