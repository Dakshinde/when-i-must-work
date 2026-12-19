from fastapi.testclient import TestClient
from app.db.database import get_db
from app.main import app


def _client(db_session):
    def override():
        yield db_session
    app.dependency_overrides[get_db] = override
    return TestClient(app)


def test_assignment_and_calendar_lists_return_successfully(db_session):
    client = _client(db_session)
    try:
        assignments = client.get('/api/v1/assignments')
        holidays = client.get('/api/v1/calendar-exceptions')
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert assignments.status_code == 200
    assert isinstance(assignments.json(), list)
    assert holidays.status_code == 200
    assert isinstance(holidays.json(), list)


def test_assignment_rejects_invalid_date_range():
    response = TestClient(app).post('/api/v1/assignments', json={
        'employee_id': 1, 'brand_process_id': 1,
        'start_date': '2027-02-02', 'end_date': '2027-02-01'
    })
    assert response.status_code == 422


def test_weekly_off_rejects_invalid_weekday():
    response = TestClient(app).post('/api/v1/employees/1/weekly-offs', json={'weekday': 7})
    assert response.status_code == 422


def test_leave_rejects_invalid_status():
    response = TestClient(app).post('/api/v1/availability-exceptions', json={
        'employee_id': 1, 'start_date': '2027-01-01', 'end_date': '2027-01-02', 'status': 'Maybe'
    })
    assert response.status_code == 422


def test_leave_rejects_invalid_date_range():
    response = TestClient(app).post('/api/v1/availability-exceptions', json={
        'employee_id': 1, 'start_date': '2027-01-03', 'end_date': '2027-01-02'
    })
    assert response.status_code == 422
