from uuid import uuid4

from fastapi.testclient import TestClient

from app.db.database import get_db
from app.main import app


def _client_for(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_create_and_list_brand(db_session):
    client = _client_for(db_session)
    name = f"Brand {uuid4().hex[:8]}"
    try:
        created = client.post("/api/v1/brands", json={"name": name, "color": "#336699"})
        listed = client.get("/api/v1/brands")
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert created.status_code == 201
    assert created.json()["color"] == "#336699"
    assert any(item["name"] == name for item in listed.json())


def test_duplicate_brand_name_returns_conflict(db_session):
    client = _client_for(db_session)
    name = f"Brand {uuid4().hex[:8]}"
    try:
        first = client.post("/api/v1/brands", json={"name": name})
        second = client.post("/api/v1/brands", json={"name": name})
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert first.status_code == 201
    assert second.status_code == 409


def test_create_process_and_reject_duplicate_code(db_session):
    client = _client_for(db_session)
    suffix = uuid4().hex[:8]
    payload = {"code": f"P{suffix}", "name": f"Process {suffix}"}
    try:
        first = client.post("/api/v1/processes", json=payload)
        second = client.post("/api/v1/processes", json={**payload, "name": f"Other {suffix}"})
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert first.status_code == 201
    assert second.status_code == 409


def test_brand_process_creation_and_weekday_update(db_session):
    client = _client_for(db_session)
    suffix = uuid4().hex[:8]
    try:
        brand = client.post("/api/v1/brands", json={"name": f"Brand {suffix}"}).json()
        process = client.post("/api/v1/processes", json={"code": f"P{suffix}", "name": f"Process {suffix}"}).json()
        created = client.post("/api/v1/brand-processes", json={
            "brand_id": brand["id"], "process_id": process["id"], "min_staff": 3,
            "operating_weekdays": [0, 1, 2, 3, 4],
        })
        updated = client.patch(f"/api/v1/brand-processes/{created.json()['id']}", json={"min_staff": 4, "operating_weekdays": [1, 3, 5]})
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert created.status_code == 201
    assert created.json()["operating_weekdays"] == [0, 1, 2, 3, 4]
    assert updated.status_code == 200
    assert updated.json()["min_staff"] == 4
    assert updated.json()["operating_weekdays"] == [1, 3, 5]


def test_duplicate_brand_process_pair_returns_conflict(db_session):
    client = _client_for(db_session)
    suffix = uuid4().hex[:8]
    try:
        brand = client.post("/api/v1/brands", json={"name": f"Brand {suffix}"}).json()
        process = client.post("/api/v1/processes", json={"code": f"P{suffix}", "name": f"Process {suffix}"}).json()
        payload = {"brand_id": brand["id"], "process_id": process["id"], "min_staff": 1}
        first = client.post("/api/v1/brand-processes", json=payload)
        second = client.post("/api/v1/brand-processes", json=payload)
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert first.status_code == 201
    assert second.status_code == 409


def test_invalid_weekday_is_rejected(db_session):
    client = _client_for(db_session)
    suffix = uuid4().hex[:8]
    try:
        brand = client.post("/api/v1/brands", json={"name": f"Brand {suffix}"}).json()
        process = client.post("/api/v1/processes", json={"code": f"P{suffix}", "name": f"Process {suffix}"}).json()
        response = client.post("/api/v1/brand-processes", json={
            "brand_id": brand["id"], "process_id": process["id"], "min_staff": 1,
            "operating_weekdays": [0, 7],
        })
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert response.status_code == 422
