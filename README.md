# CatQR Studio

Dynamic QR code generator and URL shortener for practicing production-minded system design.

## What It Does

- Create QR codes that encode short URLs like `/r/{token}`.
- Redirect active links with `302`.
- Update destinations after QR creation.
- Soft delete QR links.
- Return `410` for deleted or expired links.
- Return `404` for non-existent tokens.
- Generate PNG QR images with a cat-themed frame.
- Record scan analytics.
- Provide a protected admin analytics dashboard at `/admin`.

## Local Development

```bash
docker compose -f docker-compose.dev.yml up --build
```

- Web: `http://localhost:5173`
- API: `http://127.0.0.1:8000`
- Admin: `http://localhost:5173/admin`
- Admin seed login: `admin@example.com` / `change-me`

## Production-Like Compose

```bash
docker compose up --build
```

Open `http://localhost:8080`.

## Verification

```bash
./scripts/verify-api.sh http://127.0.0.1:8000
```

Backend tests:

```bash
docker compose -f docker-compose.dev.yml exec api pytest --cov=app --cov-report=term-missing --cov-fail-under=85
```

Frontend tests:

```bash
docker compose -f docker-compose.dev.yml exec web npm run test:coverage
```

## Security Notes

The QR token is public because it appears in the QR code. Production update/delete flows require the private `management_key` returned at creation time through `X-QR-Management-Key`.

Admin analytics use a separate admin login with an HttpOnly cookie. Do not store admin session secrets in localStorage.
