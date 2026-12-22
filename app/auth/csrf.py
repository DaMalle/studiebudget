import secrets

from fastapi import HTTPException, Request


def generate_csrf_token(request: Request) -> str:

    token = secrets.token_urlsafe(32)

    request.session["csrf_token"] = token

    return token


def get_csrf_token(request: Request) -> str:

    token = request.session.get("csrf_token")

    if not isinstance(token, str) or not token:
        token = generate_csrf_token(request)

    return token


async def verify_csrf(request: Request) -> None:

    expected = request.session.get("csrf_token")

    submitted = request.headers.get("X-CSRF-Token")

    if submitted is None:

        content_type = (
            request.headers.get("content-type", "")
            .split(";", 1)[0]
            .strip()
            .lower()
        )

        if content_type == "application/x-www-form-urlencoded":

            form = await request.form()

            submitted = form.get("csrf_token")

    if (
        not isinstance(expected, str)
        or not isinstance(submitted, str)
        or not expected
        or not submitted
        or not secrets.compare_digest(
            submitted.encode("utf-8"),
            expected.encode("utf-8"),
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid CSRF token",
        )
