# Dynamic QR Code Generator Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a production-minded dynamic QR code service where users create short URLs, receive QR images, update/delete targets, enforce expiration, view per-link scan analytics, and let admins inspect platform-wide analytics from a protected dashboard.

**Architecture:** Use a monorepo with separate frontend and backend folders under one repository. The backend owns token generation, URL validation, QR image generation, redirects, persistence, analytics, admin authentication, and security policy. The frontend is a polished React app for creating, previewing, styling, updating, deleting, and inspecting QR codes, plus a protected admin analytics dashboard.

**Tech Stack:** FastAPI, Python 3.12, SQLAlchemy 2.x, Alembic, PostgreSQL, Redis, React, TypeScript, Vite, Tailwind CSS, Nginx, Docker, Docker Compose, pytest, pytest-cov, Vitest, React Testing Library, Playwright.

---

## Current Project State

- Repository currently contains only `README.md` and `System-Requirements.md`.
- No application code exists yet.
- `System-Requirements.md` already defines the core dynamic QR design choices:
  - Encode short URLs, not original URLs.
  - Use 302 redirects, not 301.
  - Return 410 for deleted/expired links and 404 for non-existent tokens.
  - Use URL validation, normalization, and malicious URL blocking.
  - Provide analytics by token.

## Recommended Approach

### Option A: Single FastAPI App Serving Frontend Assets

One container serves API, redirect routes, and built frontend static files.

Pros:
- Simplest deployment.
- Fewer containers.
- Easy for a prototype.

Cons:
- Frontend and backend release cadence is tightly coupled.
- Harder to tune caching and static asset delivery.
- Less representative of a production web app.

### Option B: Monorepo With Separate API, Web, DB, Redis, and Reverse Proxy

Keep frontend and backend in one repository, but deploy them as separate services through Docker Compose:

```text
qr-code-generator/
  apps/
    api/
    web/
  docker/
    nginx/
  docker-compose.yml
```

Pros:
- Satisfies "frontend and backend in one folder" while keeping clean boundaries.
- Production-ready enough for independent health checks, scaling, logs, caching, and reverse proxy routing.
- Frontend can be a rich React app without forcing FastAPI to serve all UI concerns.

Cons:
- More files and configuration.
- Slightly more Docker Compose complexity.

Recommendation: choose Option B.

### Option C: Full-Stack Next.js

Use Next.js for frontend and API routes, with PostgreSQL and Redis.

Pros:
- Very cohesive TypeScript stack.
- Good UI velocity.

Cons:
- Requirement recommends Python + FastAPI.
- Redirect and QR image generation are cleaner in Python for this project.
- Background analytics and URL validation policy are easier to keep explicit in a backend service.

## Final Architecture

```text
Browser
  |
  | /, static assets
  v
Nginx reverse proxy
  |---------------------> web container: React static app
  |
  | /api/*, /r/*
  v
api container: FastAPI
  |-- token generation
  |-- URL validation and normalization
  |-- malicious URL policy
  |-- QR image generation
  |-- redirect handling
  |-- analytics writes and reads
  |-- admin authentication and dashboard APIs
  |
  | SQL
  v
PostgreSQL
  |
  | cache / rate limit
  v
Redis
```

## Repository Layout

Create this structure:

```text
.
  apps/
    api/
      alembic/
      app/
        api/
        core/
        db/
        models/
        schemas/
        services/
        main.py
      tests/
      Dockerfile
      pyproject.toml
      alembic.ini
    web/
      src/
        components/
        lib/
        pages/
        styles/
        test/
      Dockerfile
      index.html
      package.json
      tsconfig.json
      vite.config.ts
    web-e2e/
  docker/
    nginx/
      nginx.conf
  docs/
    api.md
    operations.md
    plans/
  scripts/
    verify-api.sh
  docker-compose.yml
  docker-compose.dev.yml
  .env.example
  .gitignore
  README.md
```

## Backend Design

### Core Domain Model

`qr_links`

```sql
id BIGSERIAL PRIMARY KEY
token VARCHAR(32) UNIQUE NOT NULL
management_key_hash TEXT NULL
original_url TEXT NOT NULL
normalized_url TEXT NOT NULL
status VARCHAR(20) NOT NULL DEFAULT 'active'
style JSONB NOT NULL DEFAULT '{}'
expires_at TIMESTAMPTZ NULL
created_at TIMESTAMPTZ NOT NULL
updated_at TIMESTAMPTZ NOT NULL
deleted_at TIMESTAMPTZ NULL
```

`qr_scan_events`

```sql
id BIGSERIAL PRIMARY KEY
qr_link_id BIGINT NOT NULL REFERENCES qr_links(id)
scanned_at TIMESTAMPTZ NOT NULL
ip_hash TEXT NULL
user_agent TEXT NULL
referer TEXT NULL
```

`admin_users`

```sql
id BIGSERIAL PRIMARY KEY
email CITEXT UNIQUE NOT NULL
password_hash TEXT NOT NULL
is_active BOOLEAN NOT NULL DEFAULT true
created_at TIMESTAMPTZ NOT NULL
updated_at TIMESTAMPTZ NOT NULL
last_login_at TIMESTAMPTZ NULL
```

Indexes:

```sql
CREATE UNIQUE INDEX uq_qr_links_token ON qr_links(token);
CREATE INDEX ix_qr_links_status_expires ON qr_links(status, expires_at);
CREATE INDEX ix_qr_scan_events_link_time ON qr_scan_events(qr_link_id, scanned_at);
CREATE UNIQUE INDEX uq_admin_users_email ON admin_users(email);
```

### API Endpoints

Required endpoints:

```text
POST   /api/qr/create
GET    /api/qr/{token}
PATCH  /api/qr/{token}
DELETE /api/qr/{token}
GET    /api/qr/{token}/image
GET    /api/qr/{token}/analytics
POST   /api/admin/auth/login
POST   /api/admin/auth/logout
GET    /api/admin/auth/me
GET    /api/admin/analytics/summary
GET    /api/admin/analytics/scans-by-day
GET    /api/admin/qr
GET    /api/admin/qr/{token}
GET    /api/admin/qr/{token}/analytics
GET    /r/{token}
GET    /health/live
GET    /health/ready
```

Create request:

```json
{
  "url": "https://example.com",
  "expires_at": "2026-12-31T23:59:59Z",
  "style": {
    "theme": "cat",
    "foreground": "#1f2937",
    "background": "#fff7ed",
    "accent": "#f97316"
  }
}
```

Create response:

```json
{
  "token": "aZ91kLm8X2Pq",
  "short_url": "http://localhost:8000/r/aZ91kLm8X2Pq",
  "qr_code_url": "http://localhost:8000/api/qr/aZ91kLm8X2Pq/image",
  "original_url": "https://example.com",
  "normalized_url": "https://example.com/",
  "expires_at": "2026-12-31T23:59:59Z",
  "management_key": "returned-once-in-production-mode"
}
```

The `management_key` is important for a production deployment. The verification curl examples in `System-Requirements.md` do not include auth, so local development can allow token-only mutation through `ALLOW_INSECURE_TOKEN_MUTATIONS=true`. Production should set that to `false` and require `X-QR-Management-Key` or a real user auth layer for PATCH and DELETE.

Admin endpoints are separate from QR management keys. Production admin access should use an `admin_users` table, bcrypt password hashes, an HttpOnly SameSite session cookie or short-lived JWT cookie, CSRF protection for mutating admin endpoints, and rate limiting on login. Local development can seed one admin from `.env`.

### Token Strategy

- Use cryptographically secure random Base62 tokens.
- Default token length: 12 for production.
- Allow `TOKEN_LENGTH=8` in local test mode if desired.
- Store token in a unique database column.
- On unique violation, retry token generation up to a bounded limit, then return 503 if the system cannot allocate a token.

Pseudo-flow:

```text
for attempt in 1..5:
  token = secure_random_base62(TOKEN_LENGTH)
  try insert
  if success return token
  if unique violation continue
return 503
```

### URL Validation and Normalization

Create `apps/api/app/services/url_policy.py`.

Rules:

- Trim leading/trailing whitespace.
- Reject CR/LF to prevent header injection.
- If user enters `example.com`, normalize to `https://example.com`.
- Allow only `http` and `https`; production should prefer `https`.
- Lowercase hostname.
- Convert IDN hostnames to punycode.
- Remove default ports `:80` for HTTP and `:443` for HTTPS.
- Preserve query string order.
- Preserve fragments in redirect URL.
- Reject user info URLs such as `https://user:pass@example.com`.
- Reject empty host, malformed host, `localhost`, loopback, private, link-local, multicast, and unspecified IP literals.
- Support an env-based domain blocklist for known malicious domains.

Return semantics:

```text
Invalid format: 400 or 422
Blocked by security policy: 403 or 422
```

Use FastAPI/Pydantic for request shape validation, then custom policy code for security-specific decisions.

### Redirect Semantics

`GET /r/{token}`:

```text
1. Validate token format.
2. Look up token.
3. If not found, return 404.
4. If deleted, return 410.
5. If expired, return 410.
6. If current target is blocked, return 403.
7. Record scan event.
8. Return 302 with Location: normalized_url.
```

Headers:

```http
Cache-Control: no-store, max-age=0
Pragma: no-cache
```

Do not use 301 because URL updates, deletes, expiration, and analytics all require future scans to come back through the server.

### Analytics

Start simple:

- Insert one row per successful redirect.
- Store `ip_hash`, not raw IP.
- Store user agent and referer.
- Aggregate scans by day in SQL.
- Expose per-link analytics to the link owner view.
- Expose platform-wide analytics only through authenticated admin APIs.

Admin analytics dashboard data:

```text
total_links
active_links
deleted_links
expired_links
total_scans
scans_today
top_links_by_scan_count
recent_scans
scans_by_day
links_created_by_day
blocked_url_attempts
```

Admin API design:

```text
GET /api/admin/analytics/summary
  returns dashboard cards and top links

GET /api/admin/analytics/scans-by-day?from=2026-04-01&to=2026-04-30
  returns daily scan counts for charts

GET /api/admin/qr?status=active&search=example&page=1&page_size=25
  returns paginated QR links for operational review

GET /api/admin/qr/{token}/analytics
  returns token-level analytics with admin-only fields
```

Later production hardening:

- Move scan writes to a background queue.
- Deduplicate likely duplicate scans by `token + ip_hash + user_agent + 5-minute bucket`.
- Separate bot/crawler analytics from human scans.
- Add retention policy for scan events and optionally roll up old events into daily aggregate tables.

### QR Image Generation

Create `apps/api/app/services/qr_image.py`.

Requirements:

- QR encodes the short URL only.
- PNG response with `Content-Type: image/png`.
- Use high error correction for styled QR codes.
- Maintain quiet zone.
- Keep decorative cat elements outside critical QR finder patterns.
- Generate deterministic output for the same token/style when possible.

Themes:

```text
classic: standard high-contrast black/white QR
cat: rounded dark modules, warm background, subtle cat-ear frame, paw accent, optional whiskers outside quiet zone
```

Do not cover finder patterns with decoration. For the cat style, the safest first implementation is a normal QR code centered inside a larger image with cat ears and accents around the QR, not inside the QR matrix itself.

Image cache policy:

```http
Cache-Control: public, max-age=31536000, immutable
ETag: based on token + style hash
```

The image can be cached because it encodes `/r/{token}`. Updating the target URL does not require regenerating the QR image.

## Frontend Design

### Product Shape

Build a real app screen, not a landing page. The first viewport should be the QR creation and preview workflow.

Primary layout:

```text
Top bar
  brand: CatQR or QR Garden
  health/status indicator

Main workspace
  Left: create/update form
  Center: live QR preview
  Right: link details, actions, analytics summary

Below
  saved links table from localStorage

Admin workspace at /admin
  Login screen
  Dashboard summary cards
  Scans-by-day chart
  Top QR links table
  Recent scan events table
  Link search/filter/detail drawer
```

### Visual Direction

Use a polished, cute-but-credible style:

- Soft warm background with restrained contrast.
- Dark readable text.
- Cat-themed QR preview frame, paw accent, and small iconography.
- Avoid making the entire interface childish; the app still handles redirects and analytics.
- Use lucide icons for copy, download, delete, edit, external link, calendar, chart, refresh.
- Keep controls dense enough for repeated use.

Suggested palette:

```text
Text: #111827
Muted text: #6b7280
Panel: #ffffff
Background: #fff7ed
Primary: #2563eb
Accent: #f97316
Success: #16a34a
Danger: #dc2626
QR dark: #1f2937
```

### Frontend Features

- URL input with validation feedback.
- Expiration date/time picker.
- Style selector: Classic / Cat.
- Color controls for foreground, background, and accent.
- Create button.
- QR preview image loaded from backend endpoint.
- Copy short URL.
- Download QR PNG.
- Open short URL.
- Token lookup.
- Update target URL.
- Soft delete.
- Analytics panel with total scans and scans by day.
- Protected admin dashboard for platform-wide analytics.
- Local link history stored in localStorage for the current browser.
- Empty/loading/error states.
- Responsive layout for mobile.

### Frontend API Client

Create `apps/web/src/lib/api.ts` for public QR workflows and `apps/web/src/lib/admin-api.ts` for authenticated admin workflows.

`apps/web/src/lib/api.ts`:

```text
createQr(input)
getQr(token)
updateQr(token, input, managementKey?)
deleteQr(token, managementKey?)
getAnalytics(token)
getQrImageUrl(token, style?)
```

`apps/web/src/lib/admin-api.ts`:

```text
adminLogin(input)
adminLogout()
getAdminMe()
getAdminAnalyticsSummary()
getAdminScansByDay(range)
getAdminQrLinks(filters)
getAdminQrAnalytics(token)
```

Store locally:

```text
token
short_url
qr_code_url
management_key
last_seen_metadata
```

Admin dashboard local state should not store admin passwords or long-lived bearer tokens. Prefer HttpOnly cookies set by the backend so JavaScript cannot read the session secret.

## Docker and Deployment Design

### Development Compose

`docker-compose.dev.yml`:

```text
api: FastAPI with reload
web: Vite dev server
postgres: PostgreSQL 16
redis: Redis 7
```

Use ports:

```text
web: 5173
api: 8000
postgres: 5432
redis: 6379
```

### Production Compose

`docker-compose.yml`:

```text
nginx: public entrypoint on 8080 or 80
api: gunicorn/uvicorn workers
web: static assets served by nginx or small static container
postgres: PostgreSQL with named volume
redis: Redis with named volume if persistence is needed
```

Nginx routes:

```text
/api/* -> api:8000
/r/*   -> api:8000
/health/* -> api:8000
/admin* -> web static files
/*      -> web static files
```

Required environment variables:

```text
APP_ENV=production
PUBLIC_BASE_URL=https://your-domain.example
DATABASE_URL=postgresql+asyncpg://...
REDIS_URL=redis://redis:6379/0
TOKEN_LENGTH=12
ALLOW_INSECURE_TOKEN_MUTATIONS=false
URL_ALLOW_HTTP=false
URL_BLOCKLIST=localhost,127.0.0.1
SECRET_KEY=...
IP_HASH_SECRET=...
ADMIN_SEED_EMAIL=admin@example.com
ADMIN_SEED_PASSWORD_HASH=...
```

## Testing Strategy

Every feature task must include tests before or alongside implementation. A task is not complete until its targeted tests pass and the relevant broader suite still passes.

Backend test layers:

- Unit tests for pure services: token generation, URL policy, QR image generation, analytics aggregation.
- Repository/service tests against a test PostgreSQL database for create/update/delete/expiration behavior.
- API tests with FastAPI `TestClient` or `httpx.AsyncClient` for status codes, response schemas, auth, and redirect headers.
- Migration smoke tests to ensure Alembic can upgrade a fresh database.

Frontend test layers:

- Unit tests for `api.ts`, `storage.ts`, date formatting, validation helpers, and chart data transforms.
- Component tests with React Testing Library for forms, QR preview, history table, per-link analytics, and admin dashboard widgets.
- Route-level tests for `/` and `/admin` loading, auth redirects, and error states.
- Playwright smoke tests for create, preview, update, delete, redirect, and admin dashboard login.

Coverage gates:

```text
Backend minimum line coverage: 85%
Backend critical service coverage: 95% for token, URL policy, redirect, and analytics services
Frontend minimum line coverage: 80%
New or changed features must include meaningful tests in the same task
```

CI gates:

```text
pytest --cov=app --cov-report=term-missing --cov-fail-under=85
npm run test:coverage
npm run typecheck
npm run lint
docker compose config
```

Test data rules:

- Use deterministic fixtures for token and analytics tests.
- Use frozen time for expiration and scans-by-day tests.
- Avoid live external URL checks in unit tests.
- Use fake request IPs and hash secrets so analytics tests never store raw IP.

## Detailed Task Plan

### Task 1: Project Scaffold

Files:

- Create: `apps/api/pyproject.toml`
- Create: `apps/api/app/main.py`
- Create: `apps/web/package.json`
- Create: `apps/web/src/main.tsx`
- Create: `docker-compose.dev.yml`
- Create: `.env.example`

Steps:

1. Create backend and frontend folders.
2. Add FastAPI minimal app with `/health/live`.
3. Add Vite React TypeScript app.
4. Add development Docker Compose for API, web, PostgreSQL, and Redis.
5. Run `docker compose -f docker-compose.dev.yml config`.
6. Commit: `chore: scaffold monorepo services`.

### Task 2: Backend Configuration and Database Foundation

Files:

- Create: `apps/api/app/core/config.py`
- Create: `apps/api/app/db/session.py`
- Create: `apps/api/app/models/qr_link.py`
- Create: `apps/api/app/models/qr_scan_event.py`
- Create: `apps/api/app/models/admin_user.py`
- Create: `apps/api/alembic/env.py`
- Create: first Alembic migration.
- Test: `apps/api/tests/models/test_models.py`

Steps:

1. Define Pydantic settings from environment.
2. Configure async SQLAlchemy engine/session.
3. Add `qr_links`, `qr_scan_events`, and `admin_users` models.
4. Generate Alembic migration.
5. Run migration in dev compose.
6. Add model smoke tests.
7. Run `pytest apps/api/tests/models/test_models.py -v`.
8. Commit: `feat: add database models`.

### Task 3: URL Policy

Files:

- Create: `apps/api/app/services/url_policy.py`
- Test: `apps/api/tests/services/test_url_policy.py`

Steps:

1. Write failing tests for valid HTTPS URLs.
2. Write failing tests for scheme rejection.
3. Write failing tests for host lowercase and default port removal.
4. Write failing tests for localhost/private IP blocking.
5. Implement normalization and policy errors.
6. Run `pytest apps/api/tests/services/test_url_policy.py -v`.
7. Commit: `feat: add URL validation policy`.

### Task 4: Token Generation and QR Link Service

Files:

- Create: `apps/api/app/services/tokens.py`
- Create: `apps/api/app/services/qr_links.py`
- Test: `apps/api/tests/services/test_tokens.py`
- Test: `apps/api/tests/services/test_qr_links.py`

Steps:

1. Test token length, alphabet, and non-determinism.
2. Test DB unique collision retry using a mocked generator.
3. Implement secure Base62 token generation.
4. Implement create/get/update/delete service functions.
5. Implement soft delete and expiration checks.
6. Commit: `feat: add QR link domain service`.

### Task 5: API Routes

Files:

- Create: `apps/api/app/api/qr.py`
- Modify: `apps/api/app/main.py`
- Create: `apps/api/app/schemas/qr.py`
- Test: `apps/api/tests/api/test_qr_api.py`

Steps:

1. Add API router for create, info, update, delete, image, analytics.
2. Return status codes required by `System-Requirements.md`.
3. Include local verification compatibility for unauthenticated mutation when configured.
4. Add integration tests for all required curl scenarios.
5. Commit: `feat: expose QR API routes`.

### Task 6: Redirect Handler and Analytics Writes

Files:

- Create: `apps/api/app/api/redirects.py`
- Create: `apps/api/app/services/analytics.py`
- Test: `apps/api/tests/api/test_redirects.py`
- Test: `apps/api/tests/services/test_analytics.py`

Steps:

1. Test active redirect returns 302 and Location header.
2. Test deleted redirect returns 410.
3. Test expired redirect returns 410.
4. Test missing token returns 404.
5. Test successful redirect records scan event.
6. Add analytics aggregation by day.
7. Commit: `feat: add redirects and analytics`.

### Task 7: Admin Authentication and Analytics APIs

Files:

- Create: `apps/api/app/api/admin_auth.py`
- Create: `apps/api/app/api/admin_analytics.py`
- Create: `apps/api/app/services/admin_auth.py`
- Create: `apps/api/app/services/admin_analytics.py`
- Create: `apps/api/app/schemas/admin.py`
- Test: `apps/api/tests/services/test_admin_auth.py`
- Test: `apps/api/tests/services/test_admin_analytics.py`
- Test: `apps/api/tests/api/test_admin_api.py`

Steps:

1. Write failing tests for admin login success, login failure, logout, and `me`.
2. Write failing tests that unauthenticated admin analytics requests return 401.
3. Write failing tests for summary metrics: total links, active links, deleted links, expired links, total scans, and scans today.
4. Write failing tests for scans-by-day date filtering.
5. Implement password hashing and session cookie/JWT cookie creation.
6. Implement admin analytics aggregation queries.
7. Implement paginated QR link admin listing with status/search filters.
8. Run `pytest apps/api/tests/services/test_admin_auth.py apps/api/tests/services/test_admin_analytics.py apps/api/tests/api/test_admin_api.py -v`.
9. Commit: `feat: add admin analytics APIs`.

### Task 8: QR Image Generation With Cat Theme

Files:

- Create: `apps/api/app/services/qr_image.py`
- Test: `apps/api/tests/services/test_qr_image.py`
- Test: `apps/api/tests/api/test_qr_image_api.py`

Steps:

1. Test image endpoint returns `image/png`.
2. Test QR image generation uses short URL, not original URL.
3. Implement classic PNG QR.
4. Implement cat-themed frame around QR while preserving quiet zone.
5. Add cache headers and ETag.
6. Commit: `feat: add QR image generation`.

### Task 9: Frontend Foundation

Files:

- Create: `apps/web/src/lib/api.ts`
- Create: `apps/web/src/lib/storage.ts`
- Create: `apps/web/src/lib/admin-api.ts`
- Create: `apps/web/src/styles/globals.css`
- Modify: `apps/web/src/main.tsx`
- Test: `apps/web/src/lib/api.test.ts`
- Test: `apps/web/src/lib/admin-api.test.ts`
- Test: `apps/web/src/lib/storage.test.ts`

Steps:

1. Configure Vite, React, TypeScript, Tailwind CSS, and lucide-react.
2. Add typed API client.
3. Add typed admin API client.
4. Add localStorage helper for created links and management keys.
5. Add global theme CSS.
6. Add Vitest and React Testing Library setup.
7. Add unit tests for API clients and storage helpers.
8. Run `npm test -- --run`.
9. Commit: `feat: add frontend foundation`.

### Task 10: Frontend QR Workspace

Files:

- Create: `apps/web/src/components/QrCreateForm.tsx`
- Create: `apps/web/src/components/QrPreview.tsx`
- Create: `apps/web/src/components/QrDetailsPanel.tsx`
- Create: `apps/web/src/components/QrHistoryTable.tsx`
- Create: `apps/web/src/components/AnalyticsPanel.tsx`
- Modify: `apps/web/src/main.tsx`
- Test: `apps/web/src/components/QrCreateForm.test.tsx`
- Test: `apps/web/src/components/QrPreview.test.tsx`
- Test: `apps/web/src/components/QrDetailsPanel.test.tsx`
- Test: `apps/web/src/components/AnalyticsPanel.test.tsx`

Steps:

1. Write component tests for URL validation, create submission, and error rendering.
2. Build URL and expiration form.
3. Add Classic/Cat style selector.
4. Add QR preview with cat-themed frame.
5. Add copy, download, open, update, and delete actions.
6. Add history table from localStorage.
7. Add analytics panel with total scans and daily counts.
8. Add loading and error states.
9. Add responsive CSS checks for desktop and mobile.
10. Run `npm test -- --run`.
11. Commit: `feat: build QR management UI`.

### Task 11: Admin Analytics Dashboard

Files:

- Create: `apps/web/src/pages/AdminLoginPage.tsx`
- Create: `apps/web/src/pages/AdminDashboardPage.tsx`
- Create: `apps/web/src/components/admin/AdminSummaryCards.tsx`
- Create: `apps/web/src/components/admin/AdminScansChart.tsx`
- Create: `apps/web/src/components/admin/AdminQrLinksTable.tsx`
- Create: `apps/web/src/components/admin/AdminRecentScansTable.tsx`
- Create: `apps/web/src/components/admin/AdminQrDetailDrawer.tsx`
- Modify: `apps/web/src/main.tsx`
- Test: `apps/web/src/pages/AdminLoginPage.test.tsx`
- Test: `apps/web/src/pages/AdminDashboardPage.test.tsx`
- Test: `apps/web/src/components/admin/AdminSummaryCards.test.tsx`
- Test: `apps/web/src/components/admin/AdminQrLinksTable.test.tsx`

Steps:

1. Write tests for admin login success/failure states.
2. Write tests that unauthenticated users are routed to the admin login page.
3. Write tests for summary card rendering from mocked admin analytics data.
4. Write tests for QR link table filtering and empty/error states.
5. Build `/admin/login`.
6. Build `/admin` dashboard with summary cards, scans-by-day chart, top links, recent scans, and filterable QR table.
7. Build token detail drawer with per-token analytics.
8. Add loading, empty, and error states.
9. Verify the dashboard does not store passwords or readable session tokens in localStorage.
10. Run `npm test -- --run`.
11. Commit: `feat: add admin analytics dashboard`.

### Task 12: Reverse Proxy and Production Docker Compose

Files:

- Create: `apps/api/Dockerfile`
- Create: `apps/web/Dockerfile`
- Create: `docker/nginx/nginx.conf`
- Create: `docker-compose.yml`
- Modify: `.env.example`

Steps:

1. Build API image with non-root user.
2. Build frontend static assets.
3. Configure Nginx routes for `/`, `/admin`, `/api`, `/r`, and `/health`.
4. Add health checks for services.
5. Add named volumes for PostgreSQL and Redis.
6. Run `docker compose config`.
7. Run `docker compose up --build`.
8. Commit: `chore: add production compose deployment`.

### Task 13: Verification Script and Documentation

Files:

- Create: `scripts/verify-api.sh`
- Create: `docs/api.md`
- Create: `docs/operations.md`
- Modify: `README.md`

Steps:

1. Turn every curl example from `System-Requirements.md` into an executable verification script.
2. Document API request/response examples.
3. Document local development and production compose deployment.
4. Document unit test, integration test, and coverage expectations.
5. Document security trade-offs around mutation auth.
6. Document admin dashboard setup and default admin seeding.
7. Commit: `docs: add verification and operations guide`.

### Task 14: CI and Quality Gates

Files:

- Create: `.github/workflows/ci.yml`
- Modify as needed: backend/frontend config files.

Steps:

1. Add backend lint/type/test jobs with coverage enforcement.
2. Add frontend lint/type/test/build jobs with coverage enforcement.
3. Add admin dashboard component tests to the frontend test suite.
4. Add Docker build check.
5. Add API verification job if compose is available in CI.
6. Commit: `ci: add quality gates`.

## Verification Commands

Development:

```bash
docker compose -f docker-compose.dev.yml up --build
```

Backend tests:

```bash
docker compose -f docker-compose.dev.yml exec api pytest -q
docker compose -f docker-compose.dev.yml exec api pytest --cov=app --cov-report=term-missing --cov-fail-under=85
```

Frontend tests:

```bash
docker compose -f docker-compose.dev.yml exec web npm test -- --run
docker compose -f docker-compose.dev.yml exec web npm run test:coverage
```

Admin dashboard smoke test:

```bash
curl -i http://localhost:8000/api/admin/analytics/summary
# Expected before login: 401

curl -i -X POST http://localhost:8000/api/admin/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"change-me"}'
# Expected with seeded local admin: 200 and HttpOnly session cookie
```

Production compose smoke test:

```bash
docker compose up --build
./scripts/verify-api.sh http://localhost:8080
```

Required API verification:

```bash
curl -X POST http://localhost:8000/api/qr/create \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'

curl -o /dev/null -w "%{http_code}" http://localhost:8000/r/{token}
curl http://localhost:8000/api/qr/{token}
curl -X PATCH http://localhost:8000/api/qr/{token} \
  -H "Content-Type: application/json" \
  -d '{"url": "https://new-url.com"}'
curl -o /dev/null -w "%{redirect_url}" http://localhost:8000/r/{token}
curl -X DELETE http://localhost:8000/api/qr/{token}
curl -o /dev/null -w "%{http_code}" http://localhost:8000/r/{token}
curl -o /dev/null -w "%{http_code}" http://localhost:8000/r/INVALID
curl -o /dev/null -w "%{http_code} %{content_type}" http://localhost:8000/api/qr/{token}/image
curl http://localhost:8000/api/qr/{token}/analytics
```

## Production Readiness Checklist

- Token generation is cryptographically random.
- Token column has a unique database constraint.
- URL policy rejects unsafe schemes and internal hosts.
- Redirect uses 302 with no-store headers.
- Deleted and expired tokens return 410.
- Missing tokens return 404.
- Update/delete are protected in production by management key or auth.
- Rate limiting is enabled for create/update endpoints.
- Rate limiting is enabled for admin login.
- Admin dashboard APIs require authenticated admin sessions.
- Admin session secrets are not stored in localStorage.
- Raw IP addresses are not stored.
- QR image generation preserves scan reliability.
- Nginx routes API, redirect, health, admin frontend, and static frontend paths.
- Compose services have health checks.
- Database migrations are explicit and repeatable.
- Tests cover the verification scenarios.
- Unit tests cover every new service and frontend component added by the task that introduces it.
- CI enforces backend and frontend coverage thresholds.
- README documents local and production startup.

## Open Decisions Before Implementation

1. Product name: use `CatQR`, `PurrQR`, or a neutral name like `Dynamic QR Studio`.
2. Authentication: use one-time `management_key` for v1, or add full user accounts.
3. Admin auth model: single seeded admin account for v1, or full admin user management UI.
4. Public base URL: use only localhost for now, or prepare a configurable production domain.
5. Cat styling intensity: subtle frame around a reliable QR, or more aggressive stylized modules with extra scan testing.

Recommended defaults:

- Product name: `CatQR Studio`.
- Auth: `management_key` in production, local insecure mode only for requirement verification.
- Admin auth: seeded admin account in v1 with bcrypt password hash and HttpOnly session cookie.
- Base URL: configurable `PUBLIC_BASE_URL`, default `http://localhost:8000` for API-only dev and `http://localhost:8080` for compose.
- Cat style: subtle frame first, because QR scan reliability matters more than decoration.
