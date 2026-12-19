from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.routes import catalog_router, dashboard_router, workforce_router, rosters_router, scheduling_setup_router
from app.db.database import get_db

app = FastAPI(
    title="When I Must Work",
    description="Smart Workforce Roster Management System",
    version="1.0.0",
)

app.include_router(dashboard_router)
app.include_router(workforce_router)
app.include_router(catalog_router)
app.include_router(scheduling_setup_router)
app.include_router(rosters_router)


@app.get("/")
def root():
    return {"message": "When I Must Work API is running"}


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "healthy", "database": "connected"}
