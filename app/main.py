"""
Main FastAPI application factory and configuration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path
from app.config import settings
from app.database import init_db
from app.utils.logger import logger
from app.utils.helpers import ensure_storage_initialized
from app.routers import health, generation, jobs, approval, regeneration


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle - startup and shutdown events.
    """
    # Startup
    logger.info(f"Starting Image Generator API ({settings.app_env})")
    logger.info(f"Storage directory: {settings.storage_dir}")

    try:
        ensure_storage_initialized()
        init_db()
        logger.info("Application startup completed successfully")
    except Exception as e:
        logger.error(f"Startup error: {str(e)}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Image Generator API")


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.

    Returns:
        FastAPI: Configured FastAPI application
    """
    app = FastAPI(
        title="Image Generator API",
        description="API para generar contenido publicitario con IA usando OpenAI y Freepik",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router)
    app.include_router(generation.router)
    app.include_router(approval.router)
    app.include_router(regeneration.router)
    app.include_router(jobs.router)

    # Serve storage files (generated images)
    root_path = Path(__file__).parent.parent
    storage_path = root_path / "storage"
    if storage_path.exists():
        app.mount("/storage", StaticFiles(directory=storage_path), name="storage")
        logger.info(f"Mounted storage files from {storage_path}")

    # Serve ui.html at root
    ui_path = root_path / "ui.html"

    @app.get("/", include_in_schema=False)
    @app.get("/ui.html", include_in_schema=False)
    async def serve_ui():
        return FileResponse(str(ui_path))

    logger.info("FastAPI application created successfully")
    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    logger.info(
        f"Starting uvicorn server: {settings.app_host}:{settings.app_port}"
    )
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_env == "development",
        log_level=settings.log_level.lower(),
    )
