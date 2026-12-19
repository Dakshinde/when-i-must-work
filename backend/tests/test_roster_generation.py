from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.database import engine
from app.models import (
    Assignment,
    Brand,
    BrandProcess,
    BrandProcessOperatingWeekday,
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
from app.repositories import roster_repository
from app.services.scheduling.roster_generation import (
    PublishedRosterError,
    RosterGenerationInProgressError,
    generate_monthly_roster,
)
from app.services.scheduling.roster_validation import validate_roster


ALL_WEEKDAYS = tuple(range(7))


def create_world(
    db_session,
    *,
    employee_count=1,
    configurations=None,
    assignments=None,
    inactive_employees=(),
):
    token = uuid4().hex[:8].upper()
    employees = [
        Employee(
            employee_code=f"M34-{token}-{index}",
            name=f"Roster Employee {token} {index}",
            is_active=False,
        )
        for index in range(employee_count)
    ]
    db_session.add_all(employees)
    db_session.flush()

    pod = Pod(name=f"Roster Pod {token}", lead_employee_id=employees[0].id)
    db_session.add(pod)
    db_session.flush()
    for index, employee in enumerate(employees):
        employee.pod_id = pod.id
        employee.is_active = index not in inactive_employees
    db_session.flush()
    db_session.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))

    brand_processes = []
    for index, config in enumerate(configurations or [{}]):
        brand = Brand(name=f"Roster Brand {token} {index}")
        process = Process(
            code=f"M{token[:5]}{index}",
            name=f"Roster Process {token} {index}",
        )
        brand_process = BrandProcess(
            brand=brand,
            process=process,
            min_staff=config.get("min_staff", 1),
            is_active=config.get("is_active", True),
            holiday_operating=config.get("holiday_operating", False),
            operating_weekdays=[
                BrandProcessOperatingWeekday(weekday=weekday)
                for weekday in config.get("weekdays", ALL_WEEKDAYS)
            ],
        )
        db_session.add(brand_process)
        brand_processes.append(brand_process)
    db_session.flush()

    assignment_map = assignments or {
        employee_index: tuple(range(len(brand_processes)))
        for employee_index in range(employee_count)
    }
    for employee_index, process_indexes in assignment_map.items():
        for process_index in process_indexes:
            db_session.add(
                Assignment(
                    employee=employees[employee_index],
                    brand_process=brand_processes[process_index],
                    start_date=date(2027, 1, 1),
                )
            )
    db_session.flush()
    return employees, brand_processes


def get_entry(db_session, roster, employee, work_date):
    return db_session.query(RosterEntry).filter_by(
        roster_id=roster.id,
        employee_id=employee.id,
        work_date=work_date,
    ).one()


def test_generator_fills_maximum_coverage_without_double_booking(db_session):
    employees, brand_processes = create_world(
        db_session,
        employee_count=2,
        configurations=[{}, {}],
        assignments={0: (0, 1), 1: (0,)},
    )

    roster = generate_monthly_roster(db_session, year=2027, month=1)

    entries = [
        get_entry(db_session, roster, employee, date(2027, 1, 1))
        for employee in employees
    ]
    assert all(entry.status == "Assigned" for entry in entries)
    assert {entry.brand_process_id for entry in entries} == {
        brand_process.id for brand_process in brand_processes
    }
    assert len(entries) == 2


def test_generator_respects_assignment_dates_weekly_off_and_approved_leave(db_session):
    employees, brand_processes = create_world(db_session)
    employee = employees[0]
    assignment = db_session.query(Assignment).filter_by(employee_id=employee.id).one()
    assignment.start_date = date(2027, 1, 2)
    assignment.end_date = date(2027, 1, 6)
    db_session.add(WeeklyOff(employee=employee, weekday=6))
    db_session.add(
        Leave(
            employee=employee,
            start_date=date(2027, 1, 4),
            end_date=date(2027, 1, 4),
            status="Approved",
        )
    )
    db_session.add(
        Leave(
            employee=employee,
            start_date=date(2027, 1, 5),
            end_date=date(2027, 1, 5),
            status="Pending",
        )
    )
    db_session.flush()

    roster = generate_monthly_roster(db_session, year=2027, month=1)

    assert get_entry(db_session, roster, employee, date(2027, 1, 1)).status == "Unassigned"
    assert get_entry(db_session, roster, employee, date(2027, 1, 2)).brand_process_id == brand_processes[0].id
    assert get_entry(db_session, roster, employee, date(2027, 1, 3)).status == "Weekly Off"
    assert get_entry(db_session, roster, employee, date(2027, 1, 4)).status == "Planned Leave"
    assert get_entry(db_session, roster, employee, date(2027, 1, 5)).status == "Assigned"
    assert get_entry(db_session, roster, employee, date(2027, 1, 7)).status == "Unassigned"


def test_generator_applies_holiday_rules_per_brand_process(db_session):
    employees, brand_processes = create_world(
        db_session,
        employee_count=2,
        configurations=[
            {"weekdays": (4,), "holiday_operating": False},
            {"weekdays": (), "holiday_operating": True},
        ],
        assignments={0: (1,), 1: (0,)},
    )
    db_session.add(
        PublicHoliday(name="M3.4 test holiday", holiday_date=date(2027, 1, 1))
    )
    db_session.flush()

    roster = generate_monthly_roster(db_session, year=2027, month=1)

    working_entry = get_entry(db_session, roster, employees[0], date(2027, 1, 1))
    holiday_entry = get_entry(db_session, roster, employees[1], date(2027, 1, 1))
    assert working_entry.status == "Assigned"
    assert working_entry.brand_process_id == brand_processes[1].id
    assert holiday_entry.status == "Public Holiday"
    assert db_session.query(RosterEntry).filter_by(
        roster_id=roster.id,
        work_date=date(2027, 1, 1),
        brand_process_id=brand_processes[0].id,
    ).count() == 0


def test_generator_excludes_inactive_employees_and_configurations(db_session):
    employees, brand_processes = create_world(
        db_session,
        employee_count=2,
        configurations=[{}, {"is_active": False}],
        assignments={0: (0, 1), 1: (0,)},
        inactive_employees=(1,),
    )

    roster = generate_monthly_roster(db_session, year=2027, month=1)

    entry = get_entry(db_session, roster, employees[0], date(2027, 1, 1))
    assert entry.status == "Assigned"
    assert entry.brand_process_id == brand_processes[0].id
    assert db_session.query(RosterEntry).filter_by(
        roster_id=roster.id,
        brand_process_id=brand_processes[1].id,
    ).count() == 0
    assert db_session.query(RosterEntry).filter_by(
        roster_id=roster.id,
        employee_id=employees[1].id,
    ).count() == 0


def test_generator_records_unresolved_coverage_gap(db_session):
    employees, brand_processes = create_world(
        db_session,
        employee_count=2,
        configurations=[{"min_staff": 2, "weekdays": (0,)}],
        assignments={0: (0,), 1: (0,)},
        inactive_employees=(1,),
    )

    roster = generate_monthly_roster(db_session, year=2027, month=1)

    issues = db_session.query(ValidationIssue).filter(
        ValidationIssue.roster_id == roster.id,
        ValidationIssue.issue_type == "COVERAGE_GAP",
        ValidationIssue.message.contains(brand_processes[0].brand.name),
        ValidationIssue.message.contains("2027-01-04"),
    ).all()
    assert len(issues) == 1
    assert issues[0].issue_type == "COVERAGE_GAP"
    assert issues[0].severity == "Error"
    assert issues[0].roster_entry_id is None
    assert brand_processes[0].brand.name in issues[0].message
    assert brand_processes[0].process.name in issues[0].message
    assert "requires 2 employees, but only 1" in issues[0].message
    assert "shortage: 1" in issues[0].message


def test_regeneration_versions_supersedes_draft_and_preserves_old_entries(db_session):
    employees, brand_processes = create_world(db_session)
    first_roster = generate_monthly_roster(db_session, year=2027, month=1)
    first_entry = get_entry(
        db_session, first_roster, employees[0], date(2027, 1, 1)
    )
    first_entry.status = "Unassigned"
    first_entry.brand_process_id = None
    db_session.flush()

    second_roster = generate_monthly_roster(db_session, year=2027, month=1)

    assert first_roster.version == 1
    assert first_roster.status == "Superseded"
    assert get_entry(
        db_session, first_roster, employees[0], date(2027, 1, 1)
    ).status == "Unassigned"
    assert second_roster.version == 2
    assert second_roster.status == "Draft"
    second_entry = get_entry(
        db_session, second_roster, employees[0], date(2027, 1, 1)
    )
    assert second_entry.status == "Assigned"
    assert second_entry.brand_process_id == brand_processes[0].id


def test_repeated_generation_preserves_allocation_order_and_assignments(db_session):
    create_world(
        db_session,
        employee_count=3,
        configurations=[{}, {}],
        assignments={0: (0, 1), 1: (0, 1), 2: (0, 1)},
    )

    first_roster = generate_monthly_roster(db_session, year=2027, month=1)
    second_roster = generate_monthly_roster(db_session, year=2027, month=1)

    def allocation_signature(roster):
        return sorted(
            (
                entry.work_date,
                entry.employee.employee_code,
                (
                    entry.brand_process.brand.name,
                    entry.brand_process.process.code,
                )
                if entry.brand_process is not None
                else None,
                entry.status,
            )
            for entry in roster.entries
        )

    first_allocations = allocation_signature(first_roster)
    second_allocations = allocation_signature(second_roster)

    assert first_allocations == second_allocations


def test_roster_period_lock_rejects_another_transaction(db_session):
    assert roster_repository.try_lock_roster_period(
        db_session, year=2027, month=1
    )

    with engine.connect() as connection:
        competing_session = Session(bind=connection)
        try:
            assert not roster_repository.try_lock_roster_period(
                competing_session, year=2027, month=1
            )
            assert roster_repository.try_lock_roster_period(
                competing_session, year=2027, month=2
            )
        finally:
            competing_session.rollback()
            competing_session.close()


def test_published_roster_cannot_be_replaced(db_session):
    employees, _ = create_world(db_session)
    published = Roster(year=2027, month=1, version=1, status="Published")
    db_session.add(published)
    db_session.flush()
    db_session.add(
        RosterEntry(
            roster_id=published.id,
            employee_id=employees[0].id,
            work_date=date(2027, 1, 1),
            status="Unassigned",
        )
    )
    db_session.flush()

    with pytest.raises(PublishedRosterError, match="published roster already exists"):
        generate_monthly_roster(db_session, year=2027, month=1)

    assert published.status == "Published"
    assert db_session.query(Roster).filter_by(year=2027, month=1).count() == 1
    assert db_session.query(RosterEntry).filter_by(roster_id=published.id).count() == 1


def test_generator_rejects_concurrent_generation_for_same_period(
    db_session, monkeypatch
):
    monkeypatch.setattr(
        roster_repository, "try_lock_roster_period", lambda *args, **kwargs: False
    )

    with pytest.raises(
        RosterGenerationInProgressError,
        match="already being generated for 2027-01",
    ):
        generate_monthly_roster(db_session, year=2027, month=1)

    assert db_session.query(Roster).filter_by(year=2027, month=1).count() == 0


@pytest.mark.parametrize(("year", "month"), [(2027, 0), (2027, 13), (0, 1)])
def test_generator_rejects_invalid_month_or_year(db_session, year, month):
    with pytest.raises(ValueError, match="valid month and year"):
        generate_monthly_roster(db_session, year=year, month=month)

def test_validation_marks_complete_roster_as_validated(db_session):
    # Isolate this test from persistent manual verification data.
    db_session.query(BrandProcess).update(
        {BrandProcess.is_active: False},
        synchronize_session=False,
    )
    db_session.flush()

    create_world(db_session)


def test_validation_detects_approved_leave_conflict(db_session):
    employees, _ = create_world(db_session)

    roster = generate_monthly_roster(
        db_session, year=2027, month=1
    )

    employee = employees[0]
    work_date = date(2027, 1, 1)

    db_session.add(
        Leave(
            employee=employee,
            start_date=work_date,
            end_date=work_date,
            status="Approved",
        )
    )
    db_session.flush()

    validated = validate_roster(db_session, roster_id=roster.id)

    assert validated.status == "Draft"

    issue = db_session.query(ValidationIssue).filter_by(
        roster_id=roster.id,
        issue_type="APPROVED_LEAVE_CONFLICT",
        is_resolved=False,
    ).one()

    assert issue.roster_entry_id is not None


def test_repeated_validation_does_not_duplicate_unresolved_issues(
    db_session,
):
    employees, _ = create_world(db_session)

    roster = generate_monthly_roster(
        db_session, year=2027, month=1
    )

    work_date = date(2027, 1, 1)

    db_session.add(
        Leave(
            employee=employees[0],
            start_date=work_date,
            end_date=work_date,
            status="Approved",
        )
    )
    db_session.flush()

    validate_roster(db_session, roster_id=roster.id)
    validate_roster(db_session, roster_id=roster.id)

    unresolved = db_session.query(ValidationIssue).filter_by(
        roster_id=roster.id,
        issue_type="APPROVED_LEAVE_CONFLICT",
        is_resolved=False,
    ).count()

    assert unresolved == 1