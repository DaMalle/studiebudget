from fastapi import APIRouter, Request

from auth.dependencies import OptionalUser
from core.pages import login_redirect, render_page

router = APIRouter(tags=["Tasks"])


@router.get("/tasks")
async def page(request: Request, user: OptionalUser):
    if user is None:
        return login_redirect()
    return render_page(request, "tasks/index.html", user,
                       feature="tasks", page_title="Tasks")
