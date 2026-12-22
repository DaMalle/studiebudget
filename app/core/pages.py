from fastapi import Request
from fastapi.responses import RedirectResponse

from auth.csrf import get_csrf_token
from core.templates import templates


def render_page(request: Request, name: str, user: dict | None, **context):
    return templates.TemplateResponse(
        request=request,
        name=name,
        context={
            "user": user,
            "csrf_token": get_csrf_token(request),
            **context,
        },
        headers={"Cache-Control": "no-store"},
    )


def login_redirect():
    return RedirectResponse("/login", status_code=303,
                            headers={"Cache-Control": "no-store"})
