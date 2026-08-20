from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_is_hashed():

    password = "Password123!"

    hashed = hash_password(
        password
    )

    assert hashed != password


def test_password_verification():

    password = "Password123!"

    hashed = hash_password(
        password
    )

    assert verify_password(
        password,
        hashed,
    )

    assert not verify_password(
        "WrongPassword123!",
        hashed,
    )


def test_access_token_contains_subject():

    token = create_access_token(
        subject="123"
    )

    subject = decode_access_token(
        token
    )

    assert subject == "123"