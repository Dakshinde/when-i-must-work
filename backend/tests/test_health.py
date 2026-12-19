from fastapi.testclient import TestClient

from app.db.database import get_db
from app.main import app


def test_health_endpoint_uses_database(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = TestClient(app).get("/health")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "database": "connected"}
