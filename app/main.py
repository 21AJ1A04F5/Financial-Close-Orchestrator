from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.routers import orchestrations

settings = get_settings()
templates = Jinja2Templates(directory="templates")

app = FastAPI(title="Financial Close Orchestrator", version="0.1.0")
app.include_router(orchestrations.router)


@app.get("/")
def index() -> dict:
    return {
        "message": "Financial Close Orchestrator is running.",
        "docs": "/docs",
        "ui": "/ui",
        "endpoints": {
            "health": "/health",
            "run_orchestration": "POST /orchestrations/run",
        },
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "environment": settings.environment}


@app.get("/ui", response_class=HTMLResponse)
def dashboard(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("dashboard.html", {"request": request})
