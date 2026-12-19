from fastapi.testclient import TestClient

from app.db.database import get_db
from app.main import app
from app.models import Roster, RosterEntry
from app.services.scheduling.roster_generation import (
    RosterGenerationInProgressError,
)
from app.models import BrandProcess, Roster, RosterEntry

def _client(db_session):
    def override():
        yield db_session

    app.dependency_overrides[get_db] = override
    return TestClient(app)


def _unused_year(db_session):
    for year in range(9999, 8999, -1):
        if db_session.query(Roster.id).filter_by(year=year, month=1).first() is None:
            return year
    raise AssertionError("No unused roster year available for the test.")


def test_generate_roster_api_returns_version_and_generation_summary(db_session):
    year = _unused_year(db_session)
    client = _client(db_session)
    try:
        response = client.post(
            "/api/v1/rosters/generate",
            json={"year": year, "month": 1},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 201
    data = response.json()
    assert data["year"] == year
    assert data["month"] == 1
    assert data["version"] == 1
    assert data["status"] == "Draft"
    assert data["validation_status"] in {"HAS_ISSUES", "NO_ISSUES"}
    assert data["summary"]["entries_created"] == db_session.query(
        RosterEntry
    ).filter_by(roster_id=data["roster_id"]).count()
    assert data["summary"]["hard_conflicts"] == 0


def test_generate_roster_api_rejects_published_period(db_session):
    year = _unused_year(db_session)
    published = Roster(year=year, month=1, version=1, status="Published")
    db_session.add(published)
    db_session.flush()
    client = _client(db_session)
    try:
        response = client.post(
            "/api/v1/rosters/generate",
            json={"year": year, "month": 1},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409
    assert "published roster already exists" in response.json()["detail"]
    assert published.status == "Published"


def test_generate_roster_api_returns_conflict_when_generation_is_in_progress(
    db_session, monkeypatch
):
    year = _unused_year(db_session)

    def reject_generation(*args, **kwargs):
        raise RosterGenerationInProgressError(
            f"A roster is already being generated for {year}-01; please retry shortly."
        )

    monkeypatch.setattr(
        "app.api.routes.rosters.generate_monthly_roster", reject_generation
    )
    client = _client(db_session)
    try:
        response = client.post(
            "/api/v1/rosters/generate",
            json={"year": year, "month": 1},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409
    assert "already being generated" in response.json()["detail"]


def test_generate_roster_api_rejects_invalid_month():
    response = TestClient(app).post(
        "/api/v1/rosters/generate",
        json={"year": 2027, "month": 13},
    )

    assert response.status_code == 422

def test_validate_roster_api_marks_clean_roster_as_validated(db_session):
    year = _unused_year(db_session)

    # Isolate the test from persistent manual verification data.
    db_session.query(BrandProcess).update(
        {BrandProcess.is_active: False},
        synchronize_session=False,
    )

    roster = Roster(
        year=year,
        month=1,
        version=1,
        status="Draft",
    )
    db_session.add(roster)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.post(
            f"/api/v1/rosters/{roster.id}/validate"
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json()["status"] == "Validated"
    assert response.json()["validation_status"] == "NO_ISSUES"


def test_validate_roster_api_returns_404_for_missing_roster(db_session):
    client = _client(db_session)
    try:
        response = client.post("/api/v1/rosters/999999999/validate")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 404


def test_validate_roster_api_rejects_published_roster(db_session):
    year = _unused_year(db_session)

    roster = Roster(
        year=year,
        month=1,
        version=1,
        status="Published",
    )
    db_session.add(roster)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.post(
            f"/api/v1/rosters/{roster.id}/validate"
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409