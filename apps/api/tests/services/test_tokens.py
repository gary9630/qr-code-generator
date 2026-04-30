from app.services.tokens import BASE62_ALPHABET, generate_token, is_valid_token


def test_generate_token_uses_base62_and_requested_length():
    token = generate_token(12)

    assert len(token) == 12
    assert set(token) <= set(BASE62_ALPHABET)
    assert is_valid_token(token)


def test_invalid_token_rejects_path_or_punctuation_characters():
    assert not is_valid_token("../etc/passwd")
    assert not is_valid_token("abc-def")

