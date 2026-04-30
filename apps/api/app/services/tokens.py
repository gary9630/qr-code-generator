import secrets
import string


BASE62_ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase


def generate_token(length: int = 12) -> str:
    if length < 6:
        raise ValueError("Token length must be at least 6")
    return "".join(secrets.choice(BASE62_ALPHABET) for _ in range(length))


def is_valid_token(token: str) -> bool:
    return 1 <= len(token) <= 32 and all(char in BASE62_ALPHABET for char in token)

