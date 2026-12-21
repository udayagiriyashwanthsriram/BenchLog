
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.database import Base, engine
from backend import models
from backend.routers import assets, reports, dashboard


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
FAVICON_PATH = FRONTEND_DIR / "favicon.svg"


# Initialize database
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


# Create FastAPI application
app = FastAPI(
    title="BenchLog API",
    description="Laboratory Equipment and Maintenance Tracker",
    version="0.1.0",
    lifespan=lifespan
)


# Serve CSS, JavaScript and frontend assets
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


# Register API endpoints
app.include_router(assets.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")


# Serve homepage
@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


# Serve browser favicon
@app.get("/favicon.ico", include_in_schema=False)
def serve_favicon():
    return FileResponse(
        FAVICON_PATH,
        media_type="image/svg+xml"
    )


# Health check
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "message": "BenchLog API is working correctly"
    }
