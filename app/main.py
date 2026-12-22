from core.frontend import register_frontend

from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from core.config import (
    BASE_URL,
    IS_PRODUCTION,
    SESSION_SECRET,
    SESSION_TTL,
)

from auth.router import router as auth_router
from auth.sessions import close_redis
from auth.dependencies import CurrentUser, OptionalUser
from auth.csrf import get_csrf_token


BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):

    try:
        yield

    finally:
        await close_redis()


app = FastAPI(
    title="Studiebudget",
    lifespan=lifespan,
    debug=False,
    docs_url=None if IS_PRODUCTION else "/docs",
    redoc_url=None if IS_PRODUCTION else "/redoc",
    openapi_url=None if IS_PRODUCTION else "/openapi.json",
)


app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    session_cookie=(
        "__Host-studiebudget_session"
        if IS_PRODUCTION
        else "studiebudget_dev_session"
    ),
    max_age=SESSION_TTL,
    same_site="lax",
    https_only=IS_PRODUCTION,
    path="/",
)


app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=[
        urlparse(BASE_URL).hostname,
    ],
)


# templates = Jinja2Templates(
#     directory=str(BASE_DIR / "templates")
# )


app.include_router(auth_router)

register_frontend(app)


@app.get("/health")
async def health():

    return {"status": "healthy"}
