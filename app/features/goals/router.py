from fastapi import APIRouter, Request

from auth.dependencies import OptionalUser
from core.pages import login_redirect, render_page

router = APIRouter(tags=["Goals"])


@router.get("/goals")
async def page(request: Request, user: OptionalUser):
    if user is None:
        return login_redirect()
    return render_page(request, "goals/index.html", user,
                       feature="goals", page_title="Goals")
