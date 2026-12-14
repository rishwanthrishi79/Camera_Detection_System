import pytest
from app.core.security import get_password_hash, verify_password, create_access_token, decode_token


def test_password_hashing():
    password = "SuperSecretPassword123!"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_jwt_token_generation():
    user_id = "test-uuid-1234"
    role = "SECURITY_OPERATOR"
    token = create_access_token(subject=user_id, role=role)
    assert token is not None

    decoded = decode_token(token)
    assert decoded is not None
    assert decoded.get("sub") == user_id
    assert decoded.get("role") == role
