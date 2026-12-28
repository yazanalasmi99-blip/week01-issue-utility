# Week 07 — Testing and Free Deployment

- **Tests:** `tests/test_health.py`, `tests/test_api.py` (`PYTHONPATH=. pytest -q`)
- **CI:** `.github/workflows/tests.yml` (GitHub Actions on `push` and `pull_request` to `main`)
- **Database:** Neon Free PostgreSQL (`DATABASE_URL` in Render environment variables; keep credentials out of Git)
- **Hosting:** Render Free web service (build installs dependencies, start runs `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`)
- **Verification Checklist:**
  1. Open the public HTTPS URL from another device.
  2. Create and retrieve a record via `/api/issues`.
  3. Check `/health` and service logs (note cold-start sleep and temporary local filesystem).
  4. Redeploy and confirm the record persists in Neon.
  5. - Live URL: https://week01-issue-utility.onrender.com
- Swagger Docs: https://week01-issue-utility.onrender.com/docs
- Verified Checks: `GET /health` -> `200`, `GET /api/issues` -> `200`, `POST /api/issues` -> `201` (persisted in Neon PostgreSQL)
- Note: `/` temporarily returns JSON instead of a Jinja2 template to avoid a Python 3.14 / Jinja2 `500` error on Render.
