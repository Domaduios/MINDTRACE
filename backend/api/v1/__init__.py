from fastapi import APIRouter, Depends

from backend.api.deps import get_current_user
from backend.api.v1 import (
    agents,
    analytics,
    auth,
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

protected = [Depends(get_current_user)]

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(domains.router, dependencies=protected)
api_v1_router.include_router(scenarios.router, dependencies=protected)
api_v1_router.include_router(simulations.router, dependencies=protected)
api_v1_router.include_router(simulations.ws_router)
api_v1_router.include_router(agents.router, dependencies=protected)
api_v1_router.include_router(memory.router, dependencies=protected)
api_v1_router.include_router(decisions.router, dependencies=protected)
api_v1_router.include_router(experiments.router, dependencies=protected)
api_v1_router.include_router(analytics.router, dependencies=protected)
api_v1_router.include_router(reports.router, dependencies=protected)
api_v1_router.include_router(models_registry.router, dependencies=protected)
