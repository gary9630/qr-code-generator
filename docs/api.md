# CatQR API

## Public QR Endpoints

- `POST /api/qr/create`
- `GET /api/qr/{token}`
- `PATCH /api/qr/{token}`
- `DELETE /api/qr/{token}`
- `GET /api/qr/{token}/image`
- `GET /api/qr/{token}/analytics`
- `GET /r/{token}`

Production update and delete requests require `X-QR-Management-Key`. Local development can set `ALLOW_INSECURE_TOKEN_MUTATIONS=true` to match the prototype curl flow.

## Admin Endpoints

- `POST /api/admin/auth/login`
- `POST /api/admin/auth/logout`
- `GET /api/admin/auth/me`
- `GET /api/admin/analytics/summary`
- `GET /api/admin/analytics/scans-by-day?from=YYYY-MM-DD&to=YYYY-MM-DD`
- `GET /api/admin/qr`
- `GET /api/admin/qr/{token}/analytics`

Admin auth uses an HttpOnly cookie. Do not store admin session secrets in browser localStorage.

