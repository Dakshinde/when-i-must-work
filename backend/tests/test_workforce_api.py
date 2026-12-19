from uuid import uuid4

from fastapi.testclient import TestClient

from app.db.database import get_db
from app.main import app


def _client_for(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_create_employee_then_pod_assigns_lead_to_pod(db_session):
    client = _client_for(db_session)
    code = f"LEAD-{uuid4().hex[:8]}"
    try:
        employee_response = client.post(
            "/api/v1/employees",
            json={"employee_code": code, "name": "Initial Lead", "is_active": False},
        )
        assert employee_response.status_code == 201
        employee = employee_response.json()
        assert employee["pod_id"] is None
        assert employee["is_active"] is False

        pod_response = client.post(
            "/api/v1/pods",
            json={"name": f"Pod {uuid4().hex[:8]}", "lead_employee_id": employee["id"]},
        )
        assert pod_response.status_code == 201
        pod = pod_response.json()
        assert pod["lead_employee_id"] == employee["id"]
        assert pod["employee_count"] == 1

        refreshed = client.get(f"/api/v1/employees/{employee['id']}")
        assert refreshed.status_code == 200
        assert refreshed.json()["pod_id"] == pod["id"]
        assert refreshed.json()["is_active"] is True
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_active_employee_requires_pod(db_session):
    client = _client_for(db_session)
    try:
        response = client.post(
            "/api/v1/employees",
            json={"employee_code": f"EMP-{uuid4().hex[:8]}", "name": "No Pod"},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 422


def test_employee_code_must_be_unique(db_session):
    client = _client_for(db_session)
    code = f"EMP-{uuid4().hex[:8]}"
    try:
        first = client.post(
            "/api/v1/employees",
            json={"employee_code": code, "name": "First", "is_active": False},
        )
        second = client.post(
            "/api/v1/employees",
            json={"employee_code": code, "name": "Second", "is_active": False},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert first.status_code == 201
    assert second.status_code == 409


def test_employee_filters_and_pod_detail(db_session):
    client = _client_for(db_session)
    suffix = uuid4().hex[:8]
    try:
        lead = client.post(
            "/api/v1/employees",
            json={"employee_code": f"LEAD-{suffix}", "name": f"Lead {suffix}", "is_active": False},
        ).json()
        pod = client.post(
            "/api/v1/pods",
            json={"name": f"Pod {suffix}", "lead_employee_id": lead["id"]},
        ).json()
        member_response = client.post(
            "/api/v1/employees",
            json={
                "employee_code": f"MEM-{suffix}",
                "name": f"Member {suffix}",
                "pod_id": pod["id"],
                "is_active": True,
            },
        )
        assert member_response.status_code == 201

        filtered = client.get(f"/api/v1/employees?pod_id={pod['id']}&is_active=true")
        pod_detail = client.get(f"/api/v1/pods/{pod['id']}")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert filtered.status_code == 200
    assert len(filtered.json()) == 2
    assert pod_detail.status_code == 200
    assert pod_detail.json()["employee_count"] == 2


def test_employee_cannot_be_deactivated_without_removing_pod(db_session):
    client = _client_for(db_session)
    suffix = uuid4().hex[:8]
    try:
        lead = client.post(
            "/api/v1/employees",
            json={"employee_code": f"LEAD-{suffix}", "name": f"Lead {suffix}", "is_active": False},
        ).json()
        pod = client.post(
            "/api/v1/pods",
            json={"name": f"Pod {suffix}", "lead_employee_id": lead["id"]},
        ).json()
        response = client.patch(
            f"/api/v1/employees/{lead['id']}",
            json={"pod_id": None, "is_active": False},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 409
    assert pod["lead_employee_id"] == lead["id"]
