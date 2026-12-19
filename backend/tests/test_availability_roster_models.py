from datetime import date

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import configure_mappers

from app.models import (
    Brand,
    BrandProcess,
    Employee,
    Leave,
    Pod,
    Process,
    PublicHoliday,
    Roster,
    RosterEntry,
    ValidationIssue,
    WeeklyOff,
)


def create_employee_and_brand_process(session):
    employee = Employee(employee_code="EMP-ROSTER", name="Asha Rao", is_active=False)
    session.add(employee)
    session.flush()
    pod = Pod(name="Roster Pod", lead_employee_id=employee.id)
    session.add(pod)
    session.flush()
    employee.pod_id = pod.id
    employee.is_active = True
    session.flush()
    session.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))

    brand = Brand(name="Roster Brand")
    process = Process(code="ROSTER", name="Roster Process")
    session.add_all([brand, process])
    session.flush()
    brand_process = BrandProcess(brand=brand, process=process, min_staff=1)
    session.add(brand_process)
    session.flush()
    return employee, brand_process


def create_roster(session, year=2027, month=1, version=1):
    roster = Roster(year=year, month=month, version=version)
    session.add(roster)
    session.flush()
    return roster


def test_weekly_offs_allow_multiple_days_and_reject_duplicate_or_invalid(db_session):
    employee, _ = create_employee_and_brand_process(db_session)
    monday = WeeklyOff(employee=employee, weekday=0)
    sunday = WeeklyOff(employee=employee, weekday=6)
    db_session.add_all([monday, sunday])
    db_session.flush()
    assert set(employee.weekly_offs) == {monday, sunday}

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(WeeklyOff(employee_id=employee.id, weekday=0))
            db_session.flush()

    for weekday in (-1, 7):
        with pytest.raises(IntegrityError):
            with db_session.begin_nested():
                db_session.add(WeeklyOff(employee_id=employee.id, weekday=weekday))
                db_session.flush()


def test_leave_statuses_date_ranges_and_approved_blocking_contract(db_session):
    employee, _ = create_employee_and_brand_process(db_session)
    leaves = [
        Leave(employee=employee, start_date=date(2027, 1, 2), end_date=date(2027, 1, 4), status=status)
        for status in ("Pending", "Approved", "Rejected", "Cancelled")
    ]
    db_session.add_all(leaves)
    db_session.flush()

    assert all(leave.employee is employee for leave in leaves)
    assert [leave.blocks_availability for leave in leaves] == [False, True, False, False]
    assert leaves[1].start_date == date(2027, 1, 2) and leaves[1].end_date == date(2027, 1, 4)

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Leave(employee=employee, start_date=date(2027, 1, 5), end_date=date(2027, 1, 4), status="Pending"))
            db_session.flush()


def test_public_holiday_date_is_unique(db_session):
    existing_dates = set(db_session.query(PublicHoliday.holiday_date).all())
    holiday_date = date(2099, 1, 1)
    while (holiday_date,) in existing_dates:
        holiday_date = date.fromordinal(holiday_date.toordinal() + 1)
    holiday = PublicHoliday(name="Test Holiday", holiday_date=holiday_date)
    db_session.add(holiday)
    db_session.flush()
    assert holiday.is_active is True

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(PublicHoliday(name="Another Holiday", holiday_date=holiday_date))
            db_session.flush()


def test_roster_versions_and_period_constraints(db_session):
    roster = create_roster(db_session)
    another_version = create_roster(db_session, version=2)
    assert roster.status == "Draft"
    assert another_version.version == 2

    for year, month, version in ((2027, 0, 3), (2027, 13, 3), (2027, 2, 0), (2027, 2, -1), (0, 3, 1)):
        with pytest.raises(IntegrityError):
            with db_session.begin_nested():
                db_session.add(Roster(year=year, month=month, version=version))
                db_session.flush()

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Roster(year=2027, month=1, version=1))
            db_session.flush()


def test_roster_entries_enforce_status_brand_process_and_daily_uniqueness(db_session):
    employee, brand_process = create_employee_and_brand_process(db_session)
    roster = create_roster(db_session)
    assigned = RosterEntry(
        roster=roster,
        employee=employee,
        work_date=date(2027, 1, 2),
        brand_process=brand_process,
        status="Assigned",
    )
    off = RosterEntry(roster=roster, employee=employee, work_date=date(2027, 1, 3), status="Weekly Off")
    db_session.add_all([assigned, off])
    db_session.flush()

    assert assigned in roster.entries
    assert assigned.employee is employee
    assert assigned.brand_process is brand_process
    assert off.brand_process is None

    for status, process in (("Assigned", None), ("Weekly Off", brand_process)):
        with pytest.raises(IntegrityError):
            with db_session.begin_nested():
                db_session.add(RosterEntry(roster=roster, employee=employee, work_date=date(2027, 1, 5), status=status, brand_process=process))
                db_session.flush()

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(RosterEntry(roster=roster, employee=employee, work_date=date(2027, 1, 2), status="Assigned", brand_process=brand_process))
            db_session.flush()

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(RosterEntry(roster_id=99999, employee_id=99999, work_date=date(2027, 1, 6), status="Unassigned"))
            db_session.flush()

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(RosterEntry(roster=roster, employee=employee, work_date=date(2027, 1, 7), brand_process_id=99999, status="Assigned"))
            db_session.flush()


def test_validation_issues_support_errors_warnings_and_optional_entries(db_session):
    employee, brand_process = create_employee_and_brand_process(db_session)
    roster = create_roster(db_session)
    entry = RosterEntry(
        roster=roster,
        employee=employee,
        work_date=date(2027, 1, 2),
        brand_process=brand_process,
        status="Assigned",
    )
    db_session.add(entry)
    db_session.flush()
    error = ValidationIssue(roster=roster, roster_entry=entry, issue_type="COVERAGE_GAP", severity="Error", message="One additional employee is required.")
    warning = ValidationIssue(roster=roster, issue_type="UPCOMING_LEAVE", severity="Warning", message="Review planned leave.")
    db_session.add_all([error, warning])
    db_session.flush()
    configure_mappers()

    assert error in roster.validation_issues and warning in roster.validation_issues
    assert error in entry.validation_issues
    assert error.roster is roster and error.roster_entry is entry
    assert warning.roster_entry is None
    assert error.is_resolved is False


def test_holiday_operation_is_configured_on_brand_process(db_session):
    _, brand_process = create_employee_and_brand_process(db_session)
    assert brand_process.holiday_operating is False
    brand_process.holiday_operating = True
    db_session.flush()
    assert brand_process.holiday_operating is True
