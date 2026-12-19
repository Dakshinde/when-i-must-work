from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Roster, RosterEntry, ValidationIssue
from app.models.brand_process import BrandProcess
from app.models.employee import Employee
from app.models.pod import Pod


def get_latest_published_roster(
    db: Session,
    *,
    year: int,
    month: int,
) -> Roster | None:
    statement = (
        select(Roster)
        .where(
            Roster.year == year,
            Roster.month == month,
            Roster.status == "Published",
        )
        .order_by(Roster.version.desc())
        .limit(1)
    )
    return db.scalar(statement)


def get_roster_entries_for_date(
    db: Session,
    *,
    roster_id: int,
    work_date: date,
) -> list[RosterEntry]:
    statement = (
        select(RosterEntry)
        .where(
            RosterEntry.roster_id == roster_id,
            RosterEntry.work_date == work_date,
        )
        .options(
            joinedload(RosterEntry.employee)
            .joinedload(Employee.pod)
            .joinedload(Pod.lead_employee),
            joinedload(RosterEntry.brand_process).joinedload(BrandProcess.brand),
            joinedload(RosterEntry.brand_process).joinedload(BrandProcess.process),
        )
        .join(RosterEntry.employee)
        .order_by(Employee.name, Employee.employee_code)
    )
    return list(db.scalars(statement).unique().all())


def get_unresolved_issues(db: Session, *, roster_id: int) -> list[ValidationIssue]:
    statement = (
        select(ValidationIssue)
        .where(
            ValidationIssue.roster_id == roster_id,
            ValidationIssue.is_resolved.is_(False),
        )
        .order_by(ValidationIssue.severity, ValidationIssue.id)
    )
    return list(db.scalars(statement).all())
