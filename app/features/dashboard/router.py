from fastapi import APIRouter, Request

from auth.dependencies import OptionalUser
from core.pages import login_redirect, render_page

router = APIRouter(tags=["Overview"])


@router.get("/dashboard")
async def page(request: Request, user: OptionalUser):
    if user is None:
        return login_redirect()
    return render_page(request, "dashboard/index.html", user,
                       feature="dashboard", page_title="Overview")
