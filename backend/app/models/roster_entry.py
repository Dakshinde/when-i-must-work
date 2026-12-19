from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.brand_process import BrandProcess
    from app.models.employee import Employee
    from app.models.roster import Roster
    from app.models.validation_issue import ValidationIssue


class RosterEntry(Base):
    __tablename__ = "roster_entries"
    __table_args__ = (
        UniqueConstraint("roster_id", "employee_id", "work_date"),
        CheckConstraint(
            "status IN ('Assigned', 'Weekly Off', 'Planned Leave', 'Public Holiday', 'Unassigned')",
            name="status_valid",
        ),
        CheckConstraint(
            "(status = 'Assigned' AND brand_process_id IS NOT NULL) OR "
            "(status <> 'Assigned' AND brand_process_id IS NULL)",
            name="brand_process_matches_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    roster_id: Mapped[int] = mapped_column(ForeignKey("rosters.id", ondelete="RESTRICT"), nullable=False)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id", ondelete="RESTRICT"), nullable=False)
    work_date: Mapped[date] = mapped_column(Date, nullable=False)
    brand_process_id: Mapped[int | None] = mapped_column(ForeignKey("brand_processes.id", ondelete="RESTRICT"))
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    roster: Mapped[Roster] = relationship(back_populates="entries", passive_deletes="all")
    employee: Mapped[Employee] = relationship(back_populates="roster_entries", passive_deletes="all")
    brand_process: Mapped[BrandProcess | None] = relationship(back_populates="roster_entries", passive_deletes="all")
    validation_issues: Mapped[list[ValidationIssue]] = relationship(back_populates="roster_entry", passive_deletes="all")
