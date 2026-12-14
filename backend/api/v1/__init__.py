from fastapi import APIRouter

from backend.api.v1 import (
    agents,
    analytics,
    decisions,
    domains,
    experiments,
    health,
    memory,
    models_registry,
    reports,
    scenarios,
    simulations,
)

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health.router)
api_v1_router.include_router(domains.router)
api_v1_router.include_router(scenarios.router)
api_v1_router.include_router(simulations.router)
api_v1_router.include_router(simulations.ws_router)
api_v1_router.include_router(agents.router)
api_v1_router.include_router(memory.router)
api_v1_router.include_router(decisions.router)
api_v1_router.include_router(experiments.router)
api_v1_router.include_router(analytics.router)
api_v1_router.include_router(reports.router)
api_v1_router.include_router(models_registry.router)
