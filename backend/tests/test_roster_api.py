from datetime import date

from fastapi.testclient import TestClient

from app.models import ValidationIssue

from app.db.database import get_db
from app.main import app
from app.models import (
    Brand,
    BrandProcess,
    Employee,
    Pod,
    Process,
    Roster,
    RosterEntry,
)
from app.services.scheduling.roster_generation import (
    RosterGenerationInProgressError,
)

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

def _create_edit_test_data(db_session):
    employee1 = Employee(
        employee_code="EDIT001",
        name="Edit Employee One",
        is_active=False,
    )
    db_session.add(employee1)
    db_session.flush()

    pod = Pod(
        name="Edit Test Pod",
        lead_employee_id=employee1.id,
    )
    db_session.add(pod)
    db_session.flush()

    employee1.pod_id = pod.id
    employee1.is_active = True

    employee2 = Employee(
        employee_code="EDIT002",
        name="Edit Employee Two",
        pod_id=pod.id,
        is_active=True,
    )

    brand = Brand(name="Edit Test Brand")
    process = Process(code="EDT", name="Edit Test Process")

    db_session.add_all([employee2, brand, process])
    db_session.flush()

    brand_process = BrandProcess(
        brand_id=brand.id,
        process_id=process.id,
        min_staff=1,
    )
    db_session.add(brand_process)
    db_session.flush()

    return employee1, employee2, brand_process

def test_update_roster_entry_successfully(db_session):
    employee1, employee2, brand_process = _create_edit_test_data(db_session)

    roster = Roster(
        year=_unused_year(db_session),
        month=1,
        version=1,
        status="Validated",
    )
    db_session.add(roster)
    db_session.flush()

    entry = RosterEntry(
        roster_id=roster.id,
        employee_id=employee1.id,
        work_date=date(2027, 1, 4),
        brand_process_id=brand_process.id,
        status="Assigned",
    )
    db_session.add(entry)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.patch(
            f"/api/v1/rosters/{roster.id}/entries/{entry.id}",
            json={
                "employee_id": employee2.id,
                "brand_process_id": brand_process.id,
            },
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json()["employee_id"] == employee2.id
    assert response.json()["roster_status"] == "Draft"


def test_update_roster_entry_returns_404(db_session):
    roster = Roster(
        year=_unused_year(db_session),
        month=1,
        version=1,
        status="Draft",
    )
    db_session.add(roster)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.patch(
            f"/api/v1/rosters/{roster.id}/entries/999999999",
            json={"employee_id": 1, "brand_process_id": 1},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 404


def test_update_roster_entry_rejects_published_roster(db_session):
    employee1, employee2, brand_process = _create_edit_test_data(db_session)

    roster = Roster(
        year=_unused_year(db_session),
        month=1,
        version=1,
        status="Published",
    )
    db_session.add(roster)
    db_session.flush()

    entry = RosterEntry(
        roster_id=roster.id,
        employee_id=employee1.id,
        work_date=date(2027, 1, 4),
        brand_process_id=brand_process.id,
        status="Assigned",
    )
    db_session.add(entry)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.patch(
            f"/api/v1/rosters/{roster.id}/entries/{entry.id}",
            json={
                "employee_id": employee2.id,
                "brand_process_id": brand_process.id,
            },
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409


def test_update_roster_entry_rejects_duplicate_employee_date(db_session):
    employee1, employee2, brand_process = _create_edit_test_data(db_session)

    roster = Roster(
        year=_unused_year(db_session),
        month=1,
        version=1,
        status="Draft",
    )
    db_session.add(roster)
    db_session.flush()


    entry1 = RosterEntry(
        roster_id=roster.id,
        employee_id=employee1.id,
        work_date=date(2027, 1, 4),
        brand_process_id=brand_process.id,
        status="Assigned",
    )

    entry2 = RosterEntry(
        roster_id=roster.id,
        employee_id=employee2.id,
        work_date=date(2027, 1, 4),
        brand_process_id=brand_process.id,
        status="Assigned",
    )

    db_session.add_all([entry1, entry2])
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.patch(
            f"/api/v1/rosters/{roster.id}/entries/{entry1.id}",
            json={
                "employee_id": employee2.id,
                "brand_process_id": brand_process.id,
            },
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409

def test_publish_validated_roster_successfully(db_session):
    roster = Roster(
        year=_unused_year(db_session),
        month=1,
        version=1,
        status="Validated",
    )
    db_session.add(roster)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.post(
            f"/api/v1/rosters/{roster.id}/publish"
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json()["status"] == "Published"
    assert response.json()["published_at"] is not None


def test_publish_roster_returns_404(db_session):
    client = _client(db_session)
    try:
        response = client.post("/api/v1/rosters/999999999/publish")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 404


def test_publish_draft_roster_returns_409(db_session):
    roster = Roster(
        year=_unused_year(db_session),
        month=1,
        version=1,
        status="Draft",
    )
    db_session.add(roster)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.post(
            f"/api/v1/rosters/{roster.id}/publish"
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409


def test_publish_roster_with_unresolved_error_returns_409(db_session):
    roster = Roster(
        year=_unused_year(db_session),
        month=1,
        version=1,
        status="Validated",
    )
    db_session.add(roster)
    db_session.flush()

    issue = ValidationIssue(
        roster_id=roster.id,
        issue_type="TEST_ERROR",
        severity="Error",
        message="Test unresolved validation error.",
        is_resolved=False,
    )
    db_session.add(issue)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.post(
            f"/api/v1/rosters/{roster.id}/publish"
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409

def test_get_monthly_roster_returns_latest_version(db_session):
    employee1, employee2, brand_process = _create_edit_test_data(db_session)
    year = _unused_year(db_session)

    old_roster = Roster(
        year=year, month=1, version=1, status="Superseded"
    )
    latest_roster = Roster(
        year=year, month=1, version=2, status="Draft"
    )
    db_session.add_all([old_roster, latest_roster])
    db_session.flush()

    db_session.add(
        RosterEntry(
            roster_id=latest_roster.id,
            employee_id=employee1.id,
            work_date=date(year, 1, 5),
            brand_process_id=brand_process.id,
            status="Assigned",
        )
    )
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.get(
            "/api/v1/rosters",
            params={"year": year, "month": 1},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    data = response.json()
    assert data["roster_id"] == latest_roster.id
    assert data["version"] == 2
    assert data["status"] == "Draft"


def test_get_monthly_roster_returns_null_when_missing(db_session):
    year = _unused_year(db_session)

    client = _client(db_session)
    try:
        response = client.get(
            "/api/v1/rosters",
            params={"year": year, "month": 1},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json() is None


def test_get_monthly_roster_returns_entry_and_issue_details(db_session):
    employee1, employee2, brand_process = _create_edit_test_data(db_session)
    year = _unused_year(db_session)

    roster = Roster(
        year=year, month=1, version=1, status="Draft"
    )
    db_session.add(roster)
    db_session.flush()

    entry = RosterEntry(
        roster_id=roster.id,
        employee_id=employee1.id,
        work_date=date(year, 1, 5),
        brand_process_id=brand_process.id,
        status="Assigned",
    )
    db_session.add(entry)
    db_session.flush()

    issue = ValidationIssue(
        roster_id=roster.id,
        roster_entry_id=entry.id,
        issue_type="TEST_ISSUE",
        severity="Warning",
        message="Test validation warning.",
        is_resolved=False,
    )
    db_session.add(issue)
    db_session.flush()

    client = _client(db_session)
    try:
        response = client.get(
            "/api/v1/rosters",
            params={"year": year, "month": 1},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    data = response.json()

    assert len(data["entries"]) == 1
    assert data["entries"][0]["employee_name"] == employee1.name
    assert data["entries"][0]["brand_name"] == brand_process.brand.name
    assert data["entries"][0]["process_name"] == brand_process.process.name

    assert len(data["issues"]) == 1
    assert data["issues"][0]["issue_type"] == "TEST_ISSUE"
    assert data["issues"][0]["message"] == "Test validation warning."
