from fastapi import APIRouter, Request

from auth.dependencies import OptionalUser
from core.pages import login_redirect, render_page

router = APIRouter(tags=["Investments"])


@router.get("/investments")
async def page(request: Request, user: OptionalUser):
    if user is None:
        return login_redirect()
    return render_page(request, "investments/index.html", user,
                       feature="investments", page_title="Investments")
