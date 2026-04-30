#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"

echo "Creating QR code at ${BASE_URL}"
CREATE_RESPONSE="$(curl -fsS -X POST "${BASE_URL}/api/qr/create" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}')"

TOKEN="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])' <<<"${CREATE_RESPONSE}")"
MANAGEMENT_KEY="$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("management_key") or "")' <<<"${CREATE_RESPONSE}")"

echo "Token: ${TOKEN}"

REDIRECT_CODE="$(curl -o /dev/null -sS -w "%{http_code}" "${BASE_URL}/r/${TOKEN}")"
test "${REDIRECT_CODE}" = "302"

curl -fsS "${BASE_URL}/api/qr/${TOKEN}" >/dev/null

if [ -n "${MANAGEMENT_KEY}" ]; then
  curl -fsS -X PATCH "${BASE_URL}/api/qr/${TOKEN}" \
    -H "Content-Type: application/json" \
    -H "X-QR-Management-Key: ${MANAGEMENT_KEY}" \
    -d '{"url": "https://new-url.com"}' >/dev/null
else
  curl -fsS -X PATCH "${BASE_URL}/api/qr/${TOKEN}" \
    -H "Content-Type: application/json" \
    -d '{"url": "https://new-url.com"}' >/dev/null
fi

REDIRECT_URL="$(curl -o /dev/null -sS -w "%{redirect_url}" "${BASE_URL}/r/${TOKEN}")"
test "${REDIRECT_URL}" = "https://new-url.com/"

IMAGE_RESULT="$(curl -o /dev/null -sS -w "%{http_code} %{content_type}" "${BASE_URL}/api/qr/${TOKEN}/image")"
test "${IMAGE_RESULT}" = "200 image/png"

curl -fsS "${BASE_URL}/api/qr/${TOKEN}/analytics" >/dev/null

if [ -n "${MANAGEMENT_KEY}" ]; then
  curl -fsS -X DELETE "${BASE_URL}/api/qr/${TOKEN}" \
    -H "X-QR-Management-Key: ${MANAGEMENT_KEY}" >/dev/null
else
  curl -fsS -X DELETE "${BASE_URL}/api/qr/${TOKEN}" >/dev/null
fi

GONE_CODE="$(curl -o /dev/null -sS -w "%{http_code}" "${BASE_URL}/r/${TOKEN}")"
test "${GONE_CODE}" = "410"

MISSING_CODE="$(curl -o /dev/null -sS -w "%{http_code}" "${BASE_URL}/r/INVALID")"
test "${MISSING_CODE}" = "404"

echo "API verification passed"

