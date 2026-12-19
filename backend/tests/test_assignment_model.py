from datetime import date

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import configure_mappers

from app.models import Assignment, Brand, BrandProcess, Employee, Pod, Process


def create_employee_and_brand_processes(session):
    employee = Employee(employee_code="EMP-A", name="Asha Rao", is_active=False)
    session.add(employee)
    session.flush()
    pod = Pod(name="Operations", lead_employee_id=employee.id)
    session.add(pod)
    session.flush()
    employee.pod_id = pod.id
    employee.is_active = True
    session.flush()
    session.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))

    brand_one = Brand(name="Brand One")
    brand_two = Brand(name="Brand Two")
    process_one = Process(code="P1", name="Process One")
    process_two = Process(code="P2", name="Process Two")
    session.add_all([brand_one, brand_two, process_one, process_two])
    session.flush()
    first = BrandProcess(brand=brand_one, process=process_one, min_staff=1)
    second = BrandProcess(brand=brand_one, process=process_two, min_staff=1)
    third = BrandProcess(brand=brand_two, process=process_one, min_staff=1)
    session.add_all([first, second, third])
    session.flush()
    return employee, first, second, third


def test_assignments_allow_multiple_overlapping_brand_processes(db_session):
    employee, first, second, third = create_employee_and_brand_processes(db_session)
    records = [
        Assignment(employee=employee, brand_process=first, start_date=date(2026, 1, 1), end_date=date(2026, 1, 10)),
        Assignment(employee=employee, brand_process=first, start_date=date(2026, 1, 5), end_date=date(2026, 1, 15)),
        Assignment(employee=employee, brand_process=second, start_date=date(2026, 1, 1)),
        Assignment(employee=employee, brand_process=third, start_date=date(2026, 1, 1), end_date=date(2026, 1, 1)),
    ]
    db_session.add_all(records)
    db_session.flush()
    configure_mappers()

    assert len(employee.assignments) == 4
    assert len(first.assignments) == 2
    assert records[0].employee is employee
    assert records[0].brand_process is first
    assert records[2].end_date is None
    assert records[3].start_date == records[3].end_date


def test_duplicate_assignment_start_is_rejected(db_session):
    employee, brand_process, _, _ = create_employee_and_brand_processes(db_session)
    assignment = Assignment(employee=employee, brand_process=brand_process, start_date=date(2026, 1, 1))
    db_session.add(assignment)
    db_session.flush()

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Assignment(employee_id=employee.id, brand_process_id=brand_process.id, start_date=date(2026, 1, 1)))
            db_session.flush()


def test_assignment_requires_existing_employee_and_brand_process(db_session):
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Assignment(employee_id=99999, brand_process_id=99999, start_date=date(2026, 1, 1)))
            db_session.flush()


def test_assignment_end_date_cannot_precede_start_date(db_session):
    employee, brand_process, _, _ = create_employee_and_brand_processes(db_session)
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Assignment(employee=employee, brand_process=brand_process, start_date=date(2026, 1, 2), end_date=date(2026, 1, 1)))
            db_session.flush()


def test_deactivation_preserves_assignment_history(db_session):
    employee, brand_process, _, _ = create_employee_and_brand_processes(db_session)
    assignment = Assignment(employee=employee, brand_process=brand_process, start_date=date(2026, 1, 1))
    db_session.add(assignment)
    db_session.flush()
    assignment.is_active = False
    db_session.flush()

    preserved = db_session.get(Assignment, assignment.id)
    assert preserved is not None
    assert preserved.is_active is False
    assert preserved.start_date == date(2026, 1, 1)
