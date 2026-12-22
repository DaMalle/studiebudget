from urllib.parse import urlencode

from authlib.integrations.base_client import OAuthError

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from auth.oauth import oauth

from auth.sessions import (
    create_session,
    delete_session,
)

from auth.dependencies import CurrentUser

from auth.csrf import (
    generate_csrf_token,
    verify_csrf,
)

from core.config import (
    BASE_URL,
    KEYCLOAK_CLIENT_ID,
    KEYCLOAK_ISSUER,
)


router = APIRouter(tags=["Authentication"])


@router.get("/login")
async def login(request: Request):

    return await oauth.keycloak.authorize_redirect(
        request,
        f"{BASE_URL}/callback",
    )


@router.get("/callback")
async def callback(request: Request):

    try:
        token = await oauth.keycloak.authorize_access_token(
            request
        )

    except OAuthError as exc:
        raise HTTPException(
            status_code=400,
            detail="Authentication failed",
        ) from exc

    userinfo = token.get("userinfo")
    id_token = token.get("id_token")

    if (
        not userinfo
        or not userinfo.get("sub")
        or not id_token
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid authentication response",
        )

    user = {
        "id": userinfo["sub"],
        "username": userinfo.get("preferred_username"),
        "name": userinfo.get("name"),
        "email": userinfo.get("email"),
    }

    await create_session(
        request=request,
        user=user,
        id_token=id_token,
    )

    generate_csrf_token(request)

    return RedirectResponse(
        url="/",
        status_code=303,
    )


@router.get("/api/me")
async def me(user: CurrentUser):

    return user


@router.post(
    "/logout",
    dependencies=[Depends(verify_csrf)],
)
async def logout(request: Request):

    session = await delete_session(request)

    params = {
        "client_id": KEYCLOAK_CLIENT_ID,
        "post_logout_redirect_uri": f"{BASE_URL}/",
    }

    if session and session.get("id_token"):
        params["id_token_hint"] = session["id_token"]

    logout_url = (
        f"{KEYCLOAK_ISSUER}/protocol/openid-connect/logout"
        f"?{urlencode(params)}"
    )

    return RedirectResponse(
        url=logout_url,
        status_code=303,
    )
