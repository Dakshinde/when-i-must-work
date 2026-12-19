from fastapi.testclient import TestClient

from app.db.database import get_db
from app.main import app


def test_dashboard_returns_empty_state_when_no_published_roster(db_session, monkeypatch):
    from app.services import dashboard_service

    monkeypatch.setattr(
        dashboard_service,
        "get_latest_published_roster",
        lambda db, *, year, month: None,
    )

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = TestClient(app).get("/api/v1/dashboard/today?date=2099-01-15")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json() == {
        "date": "2099-01-15",
        "roster": None,
        "summary": {
            "working": 0,
            "weekly_off": 0,
            "on_leave": 0,
            "public_holiday": 0,
            "unassigned": 0,
            "open_errors": 0,
            "warnings": 0,
        },
        "assignments": [],
        "issues": [],
    }
