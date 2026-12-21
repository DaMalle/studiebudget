
import os
import secrets

from redis.asyncio import Redis
from urllib.parse import urlencode, parse_qs


from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from authlib.integrations.starlette_client import OAuth
from starlette.middleware.sessions import SessionMiddleware


BASE_URL = os.environ["BASE_URL"]
REALM = os.environ["KEYCLOAK_REALM"]
CLIENT_ID = os.environ["KEYCLOAK_CLIENT_ID"]
CLIENT_SECRET = os.environ["KEYCLOAK_CLIENT_SECRET"]

redis_client = Redis.from_url(
    os.environ["REDIS_URL"],
    decode_responses=True,
)

ISSUER = f"{BASE_URL}/auth/realms/{REALM}"


app = FastAPI(title="Studiebudget")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    session_cookie="studiebudget_session",
    max_age=3600,
    same_site="lax",
    https_only=False,
)

templates = Jinja2Templates(directory="templates")

oauth = OAuth()

oauth.register(
    name="keycloak",
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    server_metadata_url=(
        f"{ISSUER}/.well-known/openid-configuration"
    ),
    client_kwargs={
        "scope": "openid profile email",
        "code_challenge_method": "S256",
    },
)


@app.get("/")
async def home(request: Request):
    if "csrf_token" not in request.session:
        request.session["csrf_token"] = (
            secrets.token_urlsafe(32)
        )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "user": request.session.get("user"),
            "csrf_token": request.session["csrf_token"],
        },
    )


@app.get("/login")
async def login(request: Request):
    return await oauth.keycloak.authorize_redirect(
        request,
        f"{BASE_URL}/callback",
    )


@app.get("/callback")
async def callback(request: Request):
    token = await oauth.keycloak.authorize_access_token(
        request
    )

    user = token["userinfo"]

    request.session.clear()
    session_id = secrets.token_urlsafe(32)

    await redis_client.setex(
        f"session:{session_id}",
        3600,
        token["id_token"],
    )

    request.session["session_id"] = session_id

    request.session["user"] = {
        "id": user["sub"],
        "username": user.get("preferred_username"),
        "name": user.get("name"),
        "email": user.get("email"),
    }

    return RedirectResponse("/", status_code=303)


@app.get("/api/me")
async def me(request: Request):
    user = request.session.get("user")

    if not user:
        raise HTTPException(401, "Login required")

    return user


@app.get("/api/budget")
async def budget(request: Request):
    user = request.session.get("user")

    if not user:
        raise HTTPException(401, "Login required")

    return {
        "user_id": user["id"],
        "income": 7000,
        "expenses": 4500,
        "balance": 2500,
        "currency": "DKK",
    }




@app.post("/logout")
async def logout(request: Request):
    form = await request.body()

    submitted = parse_qs(
        form.decode()
    ).get("csrf_token", [""])[0]

    expected = request.session.get("csrf_token", "")

    if not expected or not secrets.compare_digest(
        submitted, expected
    ):
        raise HTTPException(403, "Invalid CSRF token")

    session_id = request.session.get("session_id")
    id_token = None

    if session_id:
        id_token = await redis_client.getdel(
            f"session:{session_id}"
        )

    request.session.clear()

    params = {
        "client_id": CLIENT_ID,
        "post_logout_redirect_uri": f"{BASE_URL}/",
    }

    if id_token:
        params["id_token_hint"] = id_token

    logout_url = (
        f"{ISSUER}/protocol/openid-connect/logout"
        f"?{urlencode(params)}"
    )

    return RedirectResponse(
        logout_url,
        status_code=303,
    )


@app.get("/health")
async def health():
    return {"status": "healthy"}

