# Week 07: Testing and Free Deployment
- Tests: `PYTHONPATH=. pytest -q` (isolated SQLite when `DATABASE_URL` is unset)
- CI: `.github/workflows/tests.yml`
- Live: https://week01-issue-utility.onrender.com (health: `/health`)
- Render environment variables: `DATABASE_URL` (Neon), `SECRET_KEY`. Never commit them.
- Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

## Verification after deployment
- [ ] `/health` shows `"database": "postgresql"`
- [ ] Create an issue, redeploy, and the issue is still there
