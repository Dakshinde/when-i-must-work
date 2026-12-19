from calendar import monthrange
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import BrandProcess, Employee, PublicHoliday, Roster


def list_active_employees(db: Session) -> list[Employee]:
    statement = (
        select(Employee)
        .where(Employee.is_active.is_(True))
        .options(
            selectinload(Employee.assignments),
            selectinload(Employee.weekly_offs),
            selectinload(Employee.leaves),
        )
        .order_by(Employee.id)
    )
    return list(db.scalars(statement).unique().all())


def list_active_brand_processes(db: Session) -> list[BrandProcess]:
    statement = (
        select(BrandProcess)
        .where(BrandProcess.is_active.is_(True))
        .options(
            selectinload(BrandProcess.operating_weekdays),
            joinedload(BrandProcess.brand),
            joinedload(BrandProcess.process),
        )
        .order_by(BrandProcess.id)
    )
    return list(db.scalars(statement).unique().all())


def list_active_public_holidays(
    db: Session,
    *,
    year: int,
    month: int,
) -> list[PublicHoliday]:
    first_day = date(year, month, 1)
    last_day = date(year, month, monthrange(year, month)[1])
    statement = (
        select(PublicHoliday)
        .where(
            PublicHoliday.is_active.is_(True),
            PublicHoliday.holiday_date >= first_day,
            PublicHoliday.holiday_date <= last_day,
        )
        .order_by(PublicHoliday.holiday_date)
    )
    return list(db.scalars(statement).all())


def get_rosters_for_period(
    db: Session,
    *,
    year: int,
    month: int,
) -> list[Roster]:
    statement = (
        select(Roster)
        .where(Roster.year == year, Roster.month == month)
        .order_by(Roster.version.desc())
        .with_for_update()
    )
    return list(db.scalars(statement).all())


def try_lock_roster_period(db: Session, *, year: int, month: int) -> bool:
    statement = select(func.pg_try_advisory_xact_lock(year, month))
    return bool(db.scalar(statement))
