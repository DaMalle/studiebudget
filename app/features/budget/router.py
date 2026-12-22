from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query, Request, Response

from auth.dependencies import CurrentUser, OptionalUser
from core.pages import login_redirect, render_page

router = APIRouter(tags=["Budget"])
Month = Annotated[str | None, Query(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")]


def budget_context(month: str | None) -> dict:
    return {"month": month or date.today().strftime("%Y-%m"),
            "summary": {"Income": 7000, "Expenses": 4500, "Balance": 2500}}


@router.get("/budget")
async def page(request: Request, user: OptionalUser, month: Month = None):
    if user is None:
        return login_redirect()
    return render_page(request, "budget/index.html", user,
                       feature="budget", page_title="Budget",
                       **budget_context(month))


@router.get("/budget/summary")
async def summary_fragment(request: Request, user: CurrentUser, month: Month = None):
    return render_page(request, "budget/summary.html", user,
                       **budget_context(month))


@router.get("/api/budget")
async def budget(user: CurrentUser, response: Response):
    response.headers["Cache-Control"] = "no-store"
    # Existing demonstration response. Replace with user-owned queries.
    return {"user_id": user["id"], "income": 7000,
            "expenses": 4500, "balance": 2500, "currency": "DKK"}
