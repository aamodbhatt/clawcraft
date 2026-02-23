from fastapi import APIRouter

from app.api import (
    routes_activity,
    routes_agents,
    routes_approvals,
    routes_audit,
    routes_brand_voice,
    routes_billing,
    routes_demo,
    routes_health,
    routes_inbox,
    routes_integrations,
    routes_plugins,
    routes_scheduling,
    routes_secrets,
    routes_setup,
)

api_router = APIRouter()
api_router.include_router(routes_health.router)
api_router.include_router(routes_plugins.router)
api_router.include_router(routes_agents.router)
api_router.include_router(routes_activity.router)
api_router.include_router(routes_approvals.router)
api_router.include_router(routes_audit.router)
api_router.include_router(routes_brand_voice.router)
api_router.include_router(routes_billing.router)
api_router.include_router(routes_demo.router)
api_router.include_router(routes_setup.router)
api_router.include_router(routes_inbox.router)
api_router.include_router(routes_integrations.router)
api_router.include_router(routes_scheduling.router)
api_router.include_router(routes_secrets.router)
