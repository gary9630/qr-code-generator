# CatQR Operations

## Development

```bash
docker compose -f docker-compose.dev.yml up --build
```

- Web: `http://localhost:5173`
- API: `http://127.0.0.1:8000`
- Admin seed login: `admin@example.com` / `change-me`

## Production-Like Compose

```bash
docker compose up --build
```

- App and API through Nginx: `http://localhost:8080`

Change `SECRET_KEY`, `IP_HASH_SECRET`, and the seeded admin password before deploying outside local development.

## Verification

```bash
./scripts/verify-api.sh http://127.0.0.1:8000
```

Run backend and frontend tests before merging:

```bash
docker compose -f docker-compose.dev.yml exec api pytest --cov=app --cov-report=term-missing --cov-fail-under=85
docker compose -f docker-compose.dev.yml exec web npm run test:coverage
```
