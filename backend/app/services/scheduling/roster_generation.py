from calendar import monthrange
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.models import Roster, RosterEntry, ValidationIssue
from app.repositories import roster_repository
from app.services.scheduling.calendar import is_operating_day
from app.services.scheduling.eligibility import is_employee_eligible


class PublishedRosterError(Exception):
    """Raised when a period already has a published roster version."""


class RosterGenerationInProgressError(Exception):
    """Raised when another request is generating the same roster period."""


def _allocate_day(
    brand_processes,
    eligible_employees,
    monthly_assignment_counts: dict[int, int],
) -> dict[int, list[int]]:
    slots = [
        brand_process.id
        for brand_process in brand_processes
        for _ in range(brand_process.min_staff)
    ]
    slot_employee: dict[int, int] = {}
    employee_slot: dict[int, int] = {}

    def assign_slot(slot_index: int, seen_employees: set[int]) -> bool:
        brand_process_id = slots[slot_index]
        candidates = sorted(
            eligible_employees[brand_process_id],
            key=lambda employee: (
                monthly_assignment_counts.get(employee.id, 0),
                employee.id,
            ),
        )
        for employee in candidates:
            if employee.id in seen_employees:
                continue
            seen_employees.add(employee.id)
            previous_slot = employee_slot.get(employee.id)
            if previous_slot is None or assign_slot(previous_slot, seen_employees):
                slot_employee[slot_index] = employee.id
                employee_slot[employee.id] = slot_index
                return True
        return False

    for slot_index in range(len(slots)):
        assign_slot(slot_index, set())

    allocations: dict[int, list[int]] = {}
    for slot_index, employee_id in slot_employee.items():
        brand_process_id = slots[slot_index]
        allocations.setdefault(brand_process_id, []).append(employee_id)
    return allocations


def _entry_status(employee, work_date: date, public_holiday) -> str:
    if any(weekly_off.weekday == work_date.weekday() for weekly_off in employee.weekly_offs):
        return "Weekly Off"
    if any(
        leave.blocks_availability and leave.start_date <= work_date <= leave.end_date
        for leave in employee.leaves
    ):
        return "Planned Leave"
    if public_holiday is not None:
        return "Public Holiday"
    return "Unassigned"


def generate_monthly_roster(db: Session, *, year: int, month: int) -> Roster:
    try:
        date(year, month, 1)
        days_in_month = monthrange(year, month)[1]
    except (TypeError, ValueError) as error:
        raise ValueError("A valid month and year are required.") from error

    if not roster_repository.try_lock_roster_period(
        db, year=year, month=month
    ):
        raise RosterGenerationInProgressError(
            f"A roster is already being generated for {year}-{month:02d}; "
            "please retry shortly."
        )

    previous_rosters = roster_repository.get_rosters_for_period(
        db, year=year, month=month
    )
    if any(roster.status == "Published" for roster in previous_rosters):
        raise PublishedRosterError(
            f"A published roster already exists for {year}-{month:02d}; "
            "it cannot be replaced by generation."
        )

    for roster in previous_rosters:
        if roster.status == "Draft":
            roster.status = "Superseded"

    employees = roster_repository.list_active_employees(db)
    brand_processes = roster_repository.list_active_brand_processes(db)
    holidays = {
        holiday.holiday_date: holiday
        for holiday in roster_repository.list_active_public_holidays(
            db, year=year, month=month
        )
    }

    roster = Roster(
        year=year,
        month=month,
        version=max((item.version for item in previous_rosters), default=0) + 1,
        status="Draft",
        generated_at=datetime.now(timezone.utc),
    )
    db.add(roster)
    db.flush()

    monthly_assignment_counts = {employee.id: 0 for employee in employees}
    for day_number in range(1, days_in_month + 1):
        work_date = date(year, month, day_number)
        public_holiday = holidays.get(work_date)
        open_brand_processes = [
            brand_process
            for brand_process in brand_processes
            if is_operating_day(brand_process, work_date, public_holiday)
        ]
        eligible_employees = {
            brand_process.id: [
                employee
                for employee in employees
                if is_employee_eligible(employee, brand_process, work_date)
            ]
            for brand_process in open_brand_processes
        }
        allocations = _allocate_day(
            open_brand_processes,
            eligible_employees,
            monthly_assignment_counts,
        )
        assigned_brand_process = {
            employee_id: brand_process_id
            for brand_process_id, employee_ids in allocations.items()
            for employee_id in employee_ids
        }

        for employee in employees:
            brand_process_id = assigned_brand_process.get(employee.id)
            if brand_process_id is not None:
                status = "Assigned"
                monthly_assignment_counts[employee.id] += 1
            else:
                status = _entry_status(employee, work_date, public_holiday)
            db.add(
                RosterEntry(
                    roster_id=roster.id,
                    employee_id=employee.id,
                    work_date=work_date,
                    brand_process_id=brand_process_id,
                    status=status,
                )
            )

        for brand_process in open_brand_processes:
            assigned_count = len(allocations.get(brand_process.id, []))
            shortage = brand_process.min_staff - assigned_count
            if shortage <= 0:
                continue
            db.add(
                ValidationIssue(
                    roster_id=roster.id,
                    issue_type="COVERAGE_GAP",
                    severity="Error",
                    message=(
                        f"{brand_process.brand.name} / {brand_process.process.name} "
                        f"on {work_date.isoformat()} requires {brand_process.min_staff} "
                        f"employees, but only {assigned_count} could be assigned "
                        f"(shortage: {shortage}). No further eligible employees were "
                        "available under assignment, availability, and daily-capacity rules."
                    ),
                )
            )

    db.commit()
    return roster
