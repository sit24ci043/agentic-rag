
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.routes import router


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent

TEMPLATE_DIR = PROJECT_ROOT / "templates"
STATIC_DIR = PROJECT_ROOT / "static"


# Initialize FastAPI
app = FastAPI(
    title="Enterprise IT Support Agentic RAG Copilot",
    description=(
        "An intelligent enterprise assistant that uses "
        "private knowledge retrieval and web search."
    ),
    version="1.0.0",
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Configure frontend templates and static files
templates = Jinja2Templates(
    directory=str(TEMPLATE_DIR)
)

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static",
)


# Register API routes
app.include_router(
    router,
    prefix="/api",
    tags=["Agentic RAG"],
)


# Frontend home page
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )


# Health check for deployment
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Enterprise IT Support Agentic RAG Copilot",
    }
