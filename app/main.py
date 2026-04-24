from fastapi import FastAPI
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from app.api.routes import router
from app.core.config import settings

app = FastAPI(title=settings.app_name, version=settings.version)

app.include_router(router)

templates = Jinja2Templates(directory="frontend/templates")
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html")