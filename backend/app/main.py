"""
app/main.py
───────────
FastAPI application entry point.

Responsibilities:
- Create the app with CORS configured
- Register all API routers
- Schedule the daily drift computation cron job (APScheduler)
- Expose /health for container health checks
"""

import logging
from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import ingestion, analytics, jobs
from app.config import settings
from app.database import SessionLocal
from app.services import analytics as svc

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Daily cron job ────────────────────────────────────────────────────────────

def run_daily_jobs():
    """Called by APScheduler once per day. Recomputes metrics + drift scores."""
    logger.info("Cron: starting daily drift computation...")
    db = SessionLocal()
    try:
        m = svc.compute_engagement_metrics(db)
        r = svc.compute_retention_status(db)
        logger.info("Cron: done — %d metric rows, %d retention rows", m, r)
    except Exception:
        logger.exception("Cron: job failed")
    finally:
        db.close()


# ── App lifespan (startup / shutdown) ─────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    scheduler = BackgroundScheduler()
    # Run daily at 02:00 UTC
    scheduler.add_job(run_daily_jobs, "cron", hour=2, minute=0, id="daily_drift")
    scheduler.start()
    logger.info("APScheduler started — daily drift job registered at 02:00 UTC")
    yield
    # Shutdown
    scheduler.shutdown(wait=False)
    logger.info("APScheduler stopped")


# ── Application ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="Engagement Drift Analyzer",
    description=(
        "Detects gradual user disengagement using SQL-based analytics. "
        "No ML — pure window functions, CTEs, and aggregations."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow the Next.js dev server and production build
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(ingestion.router)
app.include_router(analytics.router)
app.include_router(jobs.router)


# ── Health check ──────────────────────────────────────────────────────────────

@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "service": "engagement-drift-analyzer"}


@app.get("/", tags=["System"])
def root():
    return {
        "message": "Engagement Drift Analyzer API",
        "docs": "/docs",
        "redoc": "/redoc",
    }
