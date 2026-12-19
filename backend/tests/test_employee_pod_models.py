import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import configure_mappers

from app.models import Employee, Pod


def create_pod_with_lead(session, name="Operations", employee_code="EMP-001"):
    lead = Employee(employee_code=employee_code, name="Asha Rao", is_active=False)
    session.add(lead)
    session.flush()

    pod = Pod(name=name, lead_employee_id=lead.id)
    session.add(pod)
    session.flush()

    lead.pod_id = pod.id
    lead.is_active = True
    session.flush()
    session.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
    return pod, lead


def test_pod_employees_and_lead_relationships(db_session):
    pod, lead = create_pod_with_lead(db_session)
    member = Employee(employee_code="EMP-002", name="Dev Shah", pod=pod)
    db_session.add(member)
    db_session.flush()

    configure_mappers()
    assert pod.lead_employee == lead
    assert lead.led_pod == pod
    assert lead.pod == pod
    assert set(pod.employees) == {lead, member}


def test_employee_code_must_be_unique(db_session):
    pod, lead = create_pod_with_lead(db_session)
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Employee(employee_code=lead.employee_code, name="Duplicate", pod_id=pod.id))
            db_session.flush()


def test_pod_name_must_be_unique(db_session):
    pod, _ = create_pod_with_lead(db_session)
    candidate = Employee(employee_code="EMP-002", name="Candidate", is_active=False)
    db_session.add(candidate)
    db_session.flush()
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Pod(name=pod.name, lead_employee_id=candidate.id))
            db_session.flush()


def test_lead_must_belong_to_the_same_pod(db_session):
    _, lead = create_pod_with_lead(db_session)
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Pod(name="Different Pod", lead_employee_id=lead.id))
            db_session.flush()
            db_session.execute(text("SET CONSTRAINTS fk_pods_lead_employee_id_pod_id_employees IMMEDIATE"))


def test_active_employee_requires_pod_and_name_is_required(db_session):
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Employee(employee_code="EMP-003", name="Active without pod"))
            db_session.flush()

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Employee(employee_code="EMP-004", name=None, is_active=False))
            db_session.flush()
