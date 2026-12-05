"""FastAPI application entrypoint."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.automation.scheduler import AutomationScheduler
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.core.middleware import SecurityHeadersMiddleware
from app.database.session import init_db
from app.websocket.routes import ws_router

setup_logging(settings.DEBUG)


@asynccontextmanager
async def lifespan(_: FastAPI):
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    if settings.DATABASE_URL.startswith("sqlite"):
        init_db()  # dev convenience; PostgreSQL deployments use `alembic upgrade head`
    scheduler = AutomationScheduler(settings.AUTOMATION_INTERVAL_SECONDS)
    if settings.AUTOMATION_ENABLED:
        scheduler.start()
    try:
        yield
    finally:
        if scheduler.is_running:
            await scheduler.stop()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Backend for the Clash of Clans AI War Room. All AI outputs are labelled with their "
        "`source` (mock / rule_based / statistical / model) so mock results are never presented "
        "as real predictions."
    ),
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)
app.add_middleware(SecurityHeadersMiddleware, hsts=settings.is_production)
register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_V1_PREFIX)
app.include_router(ws_router)


@app.get("/health", tags=["system"])
def health():
    return {"success": True, "data": {"status": "ok", "version": settings.APP_VERSION}}


def _resolve_frontend_dist() -> Path | None:
    env_dir = os.environ.get("FRONTEND_DIST_DIR")
    candidates = [
        Path(env_dir) if env_dir else None,
        Path(__file__).resolve().parents[1] / "frontend_dist",
        Path(__file__).resolve().parents[2] / "Frontend" / "dist",
    ]
    for candidate in candidates:
        if candidate and (candidate / "index.html").is_file():
            return candidate
    return None


_FRONTEND_DIST = _resolve_frontend_dist()
if _FRONTEND_DIST is not None:
    assets_dir = _FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

    @app.get("/", include_in_schema=False)
    def serve_spa_root():
        return FileResponse(str(_FRONTEND_DIST / "index.html"))

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa_fallback(full_path: str):
        if full_path.startswith(("api/", "ws/", "docs", "redoc", "openapi.json", "health")):
            raise HTTPException(status_code=404, detail="Not found")
        target = (_FRONTEND_DIST / full_path).resolve()
        if target.is_file() and _FRONTEND_DIST.resolve() in target.parents:
            return FileResponse(str(target))
        return FileResponse(str(_FRONTEND_DIST / "index.html"))
