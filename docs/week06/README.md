# Week 06: Secure AI Integration

## Duplicate threshold
0.2 has the best F1 on 20 hand-labeled pairs (ml/data/duplicate_pairs.csv, written with AI assistance). The same pairs chose and measured it, so the numbers are optimistic.
```
threshold precision recall f1
0.15      0.89      0.80   0.84
0.2       0.89      0.80   0.84
0.25      1.00      0.60   0.75
0.3       1.00      0.20   0.33
0.35      1.00      0.10   0.18
0.4       0.00      0.00   0.00
0.5       0.00      0.00   0.00
0.6       0.00      0.00   0.00
```
## Attacks on a local copy (TestClient)
| Attack | Request | Status | Result |
|---|---|---|---|
| Empty title | POST /api/issues | 422 | rejected |
| Script in title | GET /issues/6 | 200 | escaped, does not run |
| SQL injection string | POST /api/issues | 201 | stored as plain text, table intact |
| Edit another user's issue | PATCH /api/issues/6 | 403 | denied |
| Delete without login | DELETE /api/issues/6 | 401 | denied |

Run: `PYTHONPATH=. python3 tests/security_check.py`
