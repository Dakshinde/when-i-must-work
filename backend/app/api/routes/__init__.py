from app.api.routes.catalog import router as catalog_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.workforce import router as workforce_router
from app.api.routes.rosters import router as rosters_router
from app.api.routes.scheduling_setup import router as scheduling_setup_router

__all__ = ["dashboard_router", "workforce_router", "catalog_router", "scheduling_setup_router", "rosters_router"]
