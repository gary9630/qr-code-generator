from app.services.security import (
    create_session_token,
    hash_password,
    hmac_sha256,
    parse_session_token,
    verify_hmac,
    verify_password,
)


def test_hmac_verification_accepts_only_matching_secret():
    digest = hmac_sha256("value", "secret-a")

    assert verify_hmac("value", digest, "secret-a")
    assert not verify_hmac("value", digest, "secret-b")


def test_password_hash_verifies_without_storing_password():
    digest = hash_password("change-me", salt="fixed-salt", iterations=1000)

    assert "change-me" not in digest
    assert verify_password("change-me", digest)
    assert not verify_password("wrong", digest)


def test_admin_session_token_round_trips():
    token = create_session_token(1, "admin@example.com", "secret", 60)

    payload = parse_session_token(token, "secret")

    assert payload is not None
    assert payload.admin_id == 1
    assert parse_session_token(token, "wrong-secret") is None

