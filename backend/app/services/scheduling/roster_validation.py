from calendar import monthrange
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import (
    BrandProcess,
    PublicHoliday,
    Roster,
    RosterEntry,
    ValidationIssue,
    Employee
)
from app.services.scheduling.calendar import is_operating_day


class RosterNotValidatableError(Exception):
    """Raised when a roster cannot be validated in its current state."""


def _add_issue(
    db: Session,
    *,
    roster_id: int,
    issue_type: str,
    message: str,
    roster_entry_id: int | None = None,
) -> None:
    db.add(
        ValidationIssue(
            roster_id=roster_id,
            roster_entry_id=roster_entry_id,
            issue_type=issue_type,
            severity="Error",
            message=message,
        )
    )


def validate_roster(db: Session, *, roster_id: int) -> Roster:
    roster = db.scalar(
        select(Roster)
        .where(Roster.id == roster_id)
        .options(
            selectinload(Roster.entries)
            .selectinload(RosterEntry.employee)
            .selectinload(Employee.assignments),
            selectinload(Roster.entries)
            .selectinload(RosterEntry.employee)
            .selectinload(Employee.weekly_offs),
            selectinload(Roster.entries)
            .selectinload(RosterEntry.employee)
            .selectinload(Employee.leaves),
            selectinload(Roster.entries)
            .selectinload(RosterEntry.brand_process)
            .selectinload(BrandProcess.operating_weekdays),
            selectinload(Roster.entries)
            .selectinload(RosterEntry.brand_process)
            .joinedload(BrandProcess.brand),
            selectinload(Roster.entries)
            .selectinload(RosterEntry.brand_process)
            .joinedload(BrandProcess.process),
        )
    )

    if roster is None:
        raise LookupError(f"Roster {roster_id} was not found.")

    if roster.status in {"Published", "Superseded"}:
        raise RosterNotValidatableError(
            f"A roster with status {roster.status} cannot be validated."
        )

    first_day = date(roster.year, roster.month, 1)
    last_day = date(
        roster.year,
        roster.month,
        monthrange(roster.year, roster.month)[1],
    )

    brand_processes = list(
        db.scalars(
            select(BrandProcess)
            .where(BrandProcess.is_active.is_(True))
            .options(
                selectinload(BrandProcess.operating_weekdays),
                joinedload(BrandProcess.brand),
                joinedload(BrandProcess.process),
            )
        ).unique().all()
    )

    holidays = {
        holiday.holiday_date: holiday
        for holiday in db.scalars(
            select(PublicHoliday).where(
                PublicHoliday.is_active.is_(True),
                PublicHoliday.holiday_date >= first_day,
                PublicHoliday.holiday_date <= last_day,
            )
        ).all()
    }

    # Resolve previous findings. The current validation run will
    # recreate any issues that still exist.
    previous_issues = list(
        db.scalars(
            select(ValidationIssue).where(
                ValidationIssue.roster_id == roster_id,
                ValidationIssue.is_resolved.is_(False),
            )
        ).all()
    )

    for issue in previous_issues:
        issue.is_resolved = True

    db.flush()

    assigned_counts: dict[tuple[int, date], int] = {}

    for entry in roster.entries:
        if entry.status != "Assigned":
            continue

        employee = entry.employee
        brand_process = entry.brand_process
        work_date = entry.work_date

        if not employee.is_active:
            _add_issue(
                db,
                roster_id=roster_id,
                roster_entry_id=entry.id,
                issue_type="INACTIVE_EMPLOYEE",
                message=(
                    f"{employee.name} ({employee.employee_code}) is inactive "
                    f"but assigned on {work_date.isoformat()}."
                ),
            )

        if brand_process is None:
            _add_issue(
                db,
                roster_id=roster_id,
                roster_entry_id=entry.id,
                issue_type="INVALID_ASSIGNMENT",
                message=f"Assigned entry {entry.id} has no brand-process.",
            )
            continue

        if (
            not brand_process.is_active
            or not brand_process.brand.is_active
            or not brand_process.process.is_active
        ):
            _add_issue(
                db,
                roster_id=roster_id,
                roster_entry_id=entry.id,
                issue_type="INACTIVE_BRAND_PROCESS",
                message=(
                    f"{brand_process.brand.name} / {brand_process.process.name} "
                    f"is inactive but has an assignment on {work_date.isoformat()}."
                ),
            )

        valid_assignment = any(
            assignment.is_active
            and assignment.brand_process_id == brand_process.id
            and assignment.start_date <= work_date
            and (
                assignment.end_date is None
                or work_date <= assignment.end_date
            )
            for assignment in employee.assignments
        )

        if not valid_assignment:
            _add_issue(
                db,
                roster_id=roster_id,
                roster_entry_id=entry.id,
                issue_type="INVALID_ASSIGNMENT",
                message=(
                    f"{employee.name} has no active assignment to "
                    f"{brand_process.brand.name} / {brand_process.process.name} "
                    f"on {work_date.isoformat()}."
                ),
            )

        if any(
            weekly_off.weekday == work_date.weekday()
            for weekly_off in employee.weekly_offs
        ):
            _add_issue(
                db,
                roster_id=roster_id,
                roster_entry_id=entry.id,
                issue_type="WEEKLY_OFF_CONFLICT",
                message=(
                    f"{employee.name} is assigned on their weekly off "
                    f"({work_date.isoformat()})."
                ),
            )

        if any(
            leave.blocks_availability
            and leave.start_date <= work_date <= leave.end_date
            for leave in employee.leaves
        ):
            _add_issue(
                db,
                roster_id=roster_id,
                roster_entry_id=entry.id,
                issue_type="APPROVED_LEAVE_CONFLICT",
                message=(
                    f"{employee.name} is assigned during approved leave "
                    f"on {work_date.isoformat()}."
                ),
            )

        holiday = holidays.get(work_date)

        if brand_process.is_active and not is_operating_day(
            brand_process, work_date, holiday
        ):
            _add_issue(
                db,
                roster_id=roster_id,
                roster_entry_id=entry.id,
                issue_type="NON_OPERATING_DAY",
                message=(
                    f"{brand_process.brand.name} / {brand_process.process.name} "
                    f"is not operating on {work_date.isoformat()}."
                ),
            )

        employee_is_available = (
            employee.is_active
            and not any(
                weekly_off.weekday == work_date.weekday()
                for weekly_off in employee.weekly_offs
            )
            and not any(
                leave.blocks_availability
                and leave.start_date <= work_date <= leave.end_date
                for leave in employee.leaves
            )
        )

        assignment_is_valid = (
            brand_process.is_active
            and brand_process.brand.is_active
            and brand_process.process.is_active
            and valid_assignment
        )

        operating_day = is_operating_day(
            brand_process, work_date, holiday
        )

        if (
            employee_is_available
            and assignment_is_valid
            and operating_day
        ):
            key = (brand_process.id, work_date)
            assigned_counts[key] = assigned_counts.get(key, 0) + 1

    # Recalculate minimum staffing for every active operating
    # brand-process and every date in the roster month.
    for day_number in range(1, last_day.day + 1):
        work_date = date(roster.year, roster.month, day_number)
        holiday = holidays.get(work_date)

        for brand_process in brand_processes:
            if not is_operating_day(brand_process, work_date, holiday):
                continue

            assigned_count = assigned_counts.get(
                (brand_process.id, work_date), 0
            )
            shortage = brand_process.min_staff - assigned_count

            if shortage <= 0:
                continue

            _add_issue(
                db,
                roster_id=roster_id,
                issue_type="COVERAGE_GAP",
                message=(
                    f"{brand_process.brand.name} / {brand_process.process.name} "
                    f"on {work_date.isoformat()} requires "
                    f"{brand_process.min_staff} employees, but only "
                    f"{assigned_count} are assigned (shortage: {shortage})."
                ),
            )

    db.flush()

    unresolved_errors = db.scalar(
        select(ValidationIssue.id)
        .where(
            ValidationIssue.roster_id == roster_id,
            ValidationIssue.is_resolved.is_(False),
            ValidationIssue.severity == "Error",
        )
        .limit(1)
    )

    roster.status = "Draft" if unresolved_errors else "Validated"

    db.flush()
    return roster