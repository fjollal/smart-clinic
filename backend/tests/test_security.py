
from datetime import timedelta

from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_password_is_hashed():
    password = "SmartClinic123!"
    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")


def test_verify_correct_password():
    password = "SmartClinic123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_verify_incorrect_password():
    hashed = hash_password("SmartClinic123!")

    assert verify_password("WrongPassword", hashed) is False


def test_password_hashes_are_unique():
    password = "SmartClinic123!"

    assert hash_password(password) != hash_password(password)


def test_create_access_token():
    token = create_access_token(subject="1")

    assert isinstance(token, str)
    assert len(token.split(".")) == 3


def test_decode_valid_token():
    token = create_access_token(subject="1")
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "1"
    assert "iat" in payload
    assert "exp" in payload


def test_token_expiration_duration():
    token = create_access_token(subject="1")
    payload = decode_access_token(token)

    assert payload is not None
    assert (
        payload["exp"] - payload["iat"]
        == ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


def test_invalid_token_is_rejected():
    assert decode_access_token("invalid-token") is None


def test_expired_token_is_rejected():
    token = create_access_token(
        subject="1",
        expires_delta=timedelta(minutes=-1),
    )

    assert decode_access_token(token) is None


def test_manipulated_token_is_rejected():
    token = create_access_token(subject="1")
    header, payload, signature = token.split(".")

    modified_token = f"{header}.{payload}.invalidsignature"

    assert decode_access_token(modified_token) is None
