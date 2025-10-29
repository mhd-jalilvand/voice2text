from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

TEMPLATE_DIR = Path(__file__).resolve().parents[2] / "ui" / "templates"

templates = Jinja2Templates(directory=str(TEMPLATE_DIR))

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/ui", response_class=HTMLResponse)
async def ui_alias(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
