from typing import Annotated

from fastapi import Depends, HTTPException, Request

from auth.sessions import get_session


async def get_optional_user(
    request: Request,
) -> dict | None:

    session = await get_session(request)

    if session is None:
        return None

    return session["user"]


async def get_current_user(
    request: Request,
) -> dict:

    user = await get_optional_user(request)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Login required",
        )

    return user


CurrentUser = Annotated[
    dict,
    Depends(get_current_user),
]

OptionalUser = Annotated[
    dict | None,
    Depends(get_optional_user),
]
