from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from fastapi.security import (
    OAuth2PasswordRequestForm,
)
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.api.dependencies import (
    get_current_user,
)
from app.core.security import (
    create_access_token,
)
from app.db.session import get_db
from app.exceptions import (
    UserAlreadyExistsError,
)
from app.models.user import User
from app.schemas.auth import Token
from app.schemas.user import (
    UserCreate,
    UserRead,
)
from app.services.auth_service import (
    authenticate_user,
    create_user,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserRead,
    status_code=(
        status.HTTP_201_CREATED
    ),
)
async def register(
    data: UserCreate,
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
):

    try:
        return await create_user(
            db,
            data,
        )

    except UserAlreadyExistsError as error:

        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
            ),
            detail=str(error),
        ) from error


@router.post(
    "/token",
    response_model=Token,
)
async def login(
    form_data: Annotated[
        OAuth2PasswordRequestForm,
        Depends(),
    ],
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
):

    user = await authenticate_user(
        db,
        form_data.username,
        form_data.password,
    )

    if user is None:

        raise HTTPException(
            status_code=(
                status.HTTP_401_UNAUTHORIZED
            ),
            detail=(
                "Incorrect username "
                "or password"
            ),
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )

    token = create_access_token(
        subject=str(user.id)
    )

    return Token(
        access_token=token,
        token_type="bearer",
    )


@router.get(
    "/me",
    response_model=UserRead,
)
async def current_user(
    user: Annotated[
        User,
        Depends(get_current_user),
    ],
):

    return user