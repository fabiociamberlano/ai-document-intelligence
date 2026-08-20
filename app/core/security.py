from datetime import (
    datetime,
    timedelta,
    timezone,
)

import jwt
from jwt.exceptions import (
    InvalidTokenError,
)
from pwdlib import PasswordHash

from app.core.config import settings


password_hash = PasswordHash.recommended()


DUMMY_HASH = password_hash.hash(
    "dummy-password-used-for-timing"
)


def hash_password(
    password: str
) -> str:

    return password_hash.hash(
        password
    )


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def verify_dummy_password(
    password: str
) -> None:

    password_hash.verify(
        password,
        DUMMY_HASH,
    )


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
) -> str:

    if expires_delta is None:

        expires_delta = timedelta(
            minutes=(
                settings
                .access_token_expire_minutes
            )
        )

    expire = (
        datetime.now(timezone.utc)
        + expires_delta
    )

    payload = {
        "sub": subject,
        "exp": expire,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(
    token: str
) -> str:

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[
            settings.jwt_algorithm
        ],
    )

    subject = payload.get("sub")

    if subject is None:
        raise InvalidTokenError(
            "Token has no subject"
        )

    return subject