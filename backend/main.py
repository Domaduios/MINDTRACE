from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.api.v1 import api_v1_router
from backend.core.config import get_settings
from backend.core.exceptions import (
    MindtraceError,
    http_exception_handler,
    mindtrace_exception_handler,
)
from backend.core.logging import logger
from backend.core.rate_limit import RateLimitMiddleware
from backend.database.base import Base
from backend.database.seed import seed_database
from backend.database.session import SessionLocal, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting MINDTRACE Cognitive Simulation Platform")
    if engine.dialect.name == "sqlite":
        Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield
    logger.info("Shutting down MINDTRACE")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="MINDTRACE API",
        description="Full Cognitive Simulation & Multi-Agent Intelligence Platform",
        version=settings.APP_VERSION,
        lifespan=lifespan,
    )

    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_exception_handler(MindtraceError, mindtrace_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.include_router(api_v1_router)
    return app


app = create_app()
