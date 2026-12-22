from pathlib import Path

from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parents[1]
FEATURES_DIR = BASE_DIR / "features"

FEATURES = (
    ("dashboard", "Overview", "/dashboard"),
    ("budget", "Budget", "/budget"),
    ("goals", "Goals", "/goals"),
    ("investments", "Investments", "/investments"),
    ("meal_prep", "Meal prep", "/meal-prep"),
    ("tasks", "Tasks", "/tasks"),
)

template_dirs = [str(BASE_DIR / "templates")]
template_dirs += [
    str(FEATURES_DIR / key / "templates")
    for key, _, _ in FEATURES
]
templates = Jinja2Templates(directory=template_dirs)
templates.env.globals["navigation"] = FEATURES
