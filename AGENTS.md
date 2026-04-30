# AGENTS.md

## Project Snapshot

This repo is now a full-stack dynamic QR code app named CatQR Studio.

- Backend: `apps/api`, FastAPI, SQLAlchemy, SQLite for local direct runs, PostgreSQL in Docker Compose.
- Frontend: `apps/web`, React + Vite, local history stored in browser `localStorage`.
- Deployment: `docker-compose.dev.yml` for development, `docker-compose.yml` for production-like local compose.
- Main user flow: create a QR, scan/open `/r/{token}`, update destination without regenerating the QR image, soft delete, view analytics.
- Admin flow: `/admin` login and analytics dashboard.

## Current Development Focus

Keep the update/redirect flow stable and production-minded:

- Normal QR owners do not need a full login to update/delete. They use the private `management_key` stored locally in the browser.
- Admin analytics is a separate authenticated surface using an HttpOnly admin session cookie.
- QR tokens are public and must not be treated as authorization.
- Generated QR codes encode the short URL, not the destination URL.
- Redirects intentionally use `302` and `Cache-Control: no-store` so future destination updates are respected.

Recent bug fixes to preserve:

- The details panel should show `Destination updated.` only after the PATCH request succeeds.
- The app refreshes selected/history links from the API so stale `localStorage` metadata does not keep showing old destinations.
- Frontend API requests must preserve `Content-Type: application/json` even when adding `X-QR-Management-Key`; otherwise FastAPI treats the PATCH body as a raw string and returns `422`.
- Development short URLs should prefer `127.0.0.1` over `localhost` to avoid macOS/IPv6/Docker port collisions.

## Local Development Notes

Default documented dev ports:

- Web: `http://localhost:5173`
- API: `http://127.0.0.1:8000`
- Admin: `http://localhost:5173/admin`

Current desktop session note:

- Another Docker project was observed occupying `localhost:8000` / `127.0.0.1:8000`.
- For this session, the QR API was run on `http://127.0.0.1:8001` and Vite was restarted with `VITE_PROXY_TARGET=http://127.0.0.1:8001`.
- Do not stop unrelated Docker containers just to reclaim port 8000 unless the user explicitly approves it.

Useful local commands:

```bash
docker compose -f docker-compose.dev.yml up --build
```

```bash
PUBLIC_BASE_URL=http://127.0.0.1:8001 uv run --project apps/api --extra dev uvicorn --app-dir apps/api app.main:app --host 127.0.0.1 --port 8001
```

```bash
VITE_PROXY_TARGET=http://127.0.0.1:8001 npm run dev -- --port 5173
```

## Verification Commands

Backend:

```bash
uv run --project apps/api --extra dev python -m pytest -q
```

Frontend:

```bash
npm run test:coverage
npm run typecheck
npm run build
```

Run frontend commands from `apps/web`.

Docker config sanity check:

```bash
docker compose -f docker-compose.dev.yml config
```

API smoke test:

```bash
./scripts/verify-api.sh http://127.0.0.1:8000
```

Use `http://127.0.0.1:8001` instead when this session is running the API on 8001.

## Implementation Guidelines

- Keep frontend and backend in this repo; do not split into separate repositories.
- Add or update unit tests for every new behavior and every bug fix.
- Prefer existing app patterns over new abstractions.
- Use structured URL parsing and validation; do not add ad hoc URL string checks.
- Preserve management keys when syncing refreshed link metadata into local storage.
- Avoid caching redirect responses in a way that breaks update/delete/expiration semantics.
- Keep the cat-styled QR design, but do not place decorative elements inside the scannable QR matrix.

## Known Follow-Ups

- The admin QR list endpoint emitted local 500s when the DB contained several records. Investigate Pydantic response serialization for SQLAlchemy `QRLink` objects before relying on the admin list in manual QA.
- Current coverage is healthy, but `App.tsx` has lower line coverage than the component-level tests. Add targeted workspace tests when expanding cross-component behavior.
