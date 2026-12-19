from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.dashboard import DashboardTodayResponse
from app.services.dashboard_service import get_today_dashboard

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("/today", response_model=DashboardTodayResponse)
def read_today_dashboard(
    requested_date: date | None = Query(default=None, alias="date"),
    db: Session = Depends(get_db),
) -> DashboardTodayResponse:
    return get_today_dashboard(db, requested_date)
