from typing import Annotated

from fastapi import Depends, Path

from App.dependencies.database import sessionDep
from App.dependencies.errors import USER_NOT_FOUND
from App.models.user import User

UserID = Annotated[int, Path(ge=1, description="fetch user by ID")]


async def get_user_or_404(session: sessionDep, user_id: UserID):
    user = await session.get(User, user_id)
    if not user:
        raise USER_NOT_FOUND
    return user


UserDep = Annotated[User, Depends(get_user_or_404)]
