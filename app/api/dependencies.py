from typing import Annotated

from fastapi import (
    Depends,
    HTTPException,
    status,
)
from fastapi.security import (
    OAuth2PasswordBearer,
)
from jwt.exceptions import (
    InvalidTokenError,
)
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.security import (
    decode_access_token,
)
from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import (
    get_user_by_id,
)


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/token"
)


async def get_current_user(
    token: Annotated[
        str,
        Depends(oauth2_scheme),
    ],
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
) -> User:

    credentials_error = HTTPException(
        status_code=(
            status.HTTP_401_UNAUTHORIZED
        ),
        detail=(
            "Could not validate "
            "credentials"
        ),
        headers={
            "WWW-Authenticate": "Bearer"
        },
    )

    try:
        subject = decode_access_token(
            token
        )

        user_id = int(subject)

    except (
        InvalidTokenError,
        ValueError,
    ):
        raise credentials_error

    user = await get_user_by_id(
        db,
        user_id,
    )

    if (
        user is None
        or not user.is_active
    ):
        raise credentials_error

    return user