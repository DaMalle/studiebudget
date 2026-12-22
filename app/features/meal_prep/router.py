from fastapi import APIRouter, Request

from auth.dependencies import OptionalUser
from core.pages import login_redirect, render_page

router = APIRouter(tags=["Meal prep"])


@router.get("/meal-prep")
async def page(request: Request, user: OptionalUser):
    if user is None:
        return login_redirect()
    return render_page(request, "meal_prep/index.html", user,
                       feature="meal_prep", page_title="Meal prep")
