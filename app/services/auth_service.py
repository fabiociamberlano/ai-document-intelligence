from sqlalchemy import (
    or_,
    select,
)
from sqlalchemy.exc import (
    IntegrityError,
)
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.security import (
    hash_password,
    verify_dummy_password,
    verify_password,
)
from app.exceptions import (
    UserAlreadyExistsError,
)
from app.models.user import User
from app.schemas.user import (
    UserCreate,
)


async def get_user_by_id(
    db: AsyncSession,
    user_id: int,
) -> User | None:

    return await db.get(
        User,
        user_id,
    )


async def get_user_by_username(
    db: AsyncSession,
    username: str,
) -> User | None:

    result = await db.execute(
        select(User).where(
            User.username == username
        )
    )

    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    data: UserCreate,
) -> User:

    result = await db.execute(
        select(User).where(
            or_(
                User.username
                == data.username,

                User.email
                == str(data.email),
            )
        )
    )

    existing_user = (
        result.scalar_one_or_none()
    )

    if existing_user is not None:
        raise UserAlreadyExistsError(
            (
                "Username or email "
                "already registered"
            )
        )

    user = User(
        username=data.username,
        email=str(data.email),
        hashed_password=hash_password(
            data.password
        ),
    )

    db.add(user)

    try:
        await db.commit()

    except IntegrityError as error:

        await db.rollback()

        raise UserAlreadyExistsError(
            (
                "Username or email "
                "already registered"
            )
        ) from error

    await db.refresh(user)

    return user


async def authenticate_user(
    db: AsyncSession,
    username: str,
    password: str,
) -> User | None:

    user = await get_user_by_username(
        db,
        username,
    )

    if user is None:

        verify_dummy_password(
            password
        )

        return None

    if not verify_password(
        password,
        user.hashed_password,
    ):
        return None

    if not user.is_active:
        return None

    return user