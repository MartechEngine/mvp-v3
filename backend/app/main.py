import logging
from pathlib import Path
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from alembic import command as alembic_command
from alembic.config import Config as AlembicConfig

from app.core.config import settings
from app.core.database import SessionLocal
from app.tasks.seed import seed_plans, seed_demo_tenant
from app.api.v1.exception_handlers import setup_exception_handlers
from app.api.v1.endpoints import auth

# Configure logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc"
)

# Set up CORS middleware - prioritize configured origins, fallback to localhost for dev
def _resolve_cors_origins() -> List[str]:
    origins = settings.CORS_ORIGINS
    if not origins:
        origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
    return origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=_resolve_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register custom exception handlers
setup_exception_handlers(app)

# Include API routers
from app.api.v1.endpoints import auth, users, projects, webhooks, billing

app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication"])
app.include_router(users.router, prefix=f"{settings.API_V1_STR}/users", tags=["Users"])
app.include_router(projects.router, prefix=f"{settings.API_V1_STR}/projects", tags=["Projects"])
app.include_router(webhooks.router, prefix=f"{settings.API_V1_STR}/webhooks", tags=["Webhooks"])
app.include_router(billing.router, prefix=f"{settings.API_V1_STR}/billing", tags=["Billing"])


def _run_db_migrations() -> None:
    """Run Alembic migrations to ensure DB schema is up to date."""
    try:
        # Point Alembic at the repository config file (backend/alembic.ini)
        alembic_ini = Path(__file__).resolve().parents[1] / "alembic.ini"
        cfg = AlembicConfig(str(alembic_ini))
        alembic_command.upgrade(cfg, "head")
        logger.info("Alembic migrations applied successfully on startup.")
    except Exception:
        logger.exception("Failed to apply Alembic migrations on startup.")


@app.on_event("startup")
def _on_startup() -> None:
    _run_db_migrations()
    # Dev-only seed (plans and optional demo tenant)
    try:
        if settings.ENV == "development" and settings.SEED_DEV_DATA:
            db = SessionLocal()
            try:
                seed_plans(db)
                if settings.SEED_WITH_DEMO and settings.SEED_DEMO_EMAIL and settings.SEED_DEMO_PASSWORD:
                    seed_demo_tenant(
                        db,
                        email=settings.SEED_DEMO_EMAIL,
                        password=settings.SEED_DEMO_PASSWORD.get_secret_value(),
                        full_name=(settings.SEED_DEMO_FULL_NAME or "Demo User"),
                    )
                logger.info("Dev seed completed.")
            finally:
                db.close()
    except Exception:
        logger.exception("Dev seed failed.")

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint to ensure the API is running."""
    return {"status": "ok"}

@app.get("/", tags=["Root"])
async def read_root():
    """Root endpoint with a welcome message."""
    return {"message": f"Welcome to the {settings.PROJECT_NAME} API"}