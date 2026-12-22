from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from auth.dependencies import OptionalUser
from core.pages import render_page
from core.templates import BASE_DIR
from features.dashboard.router import router as dashboard_router
from features.budget.router import router as budget_router
from features.goals.router import router as goals_router
from features.investments.router import router as investments_router
from features.meal_prep.router import router as meal_prep_router
from features.tasks.router import router as tasks_router


def register_frontend(app: FastAPI):
    app.mount("/static", StaticFiles(directory=BASE_DIR / "static"),
              name="static")
    for router in (dashboard_router, budget_router, goals_router,
                   investments_router, meal_prep_router, tasks_router):
        app.include_router(router)

    @app.get("/")
    async def home(request: Request, user: OptionalUser):
        if user is not None:
            return RedirectResponse("/dashboard", status_code=303,
                                    headers={"Cache-Control": "no-store"})
        return render_page(request, "index.html", user,
                           page_title="Welcome")
