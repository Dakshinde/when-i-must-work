from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.assignment import Assignment
    from app.models.leave import Leave
    from app.models.pod import Pod
    from app.models.roster_entry import RosterEntry
    from app.models.weekly_off import WeeklyOff


class Employee(Base):
    __tablename__ = "employees"
    __table_args__ = (
        UniqueConstraint("id", "pod_id"),
        CheckConstraint("length(trim(employee_code)) > 0", name="employee_code_not_blank"),
        CheckConstraint("length(trim(name)) > 0", name="name_not_blank"),
        CheckConstraint("NOT is_active OR pod_id IS NOT NULL", name="active_employee_requires_pod"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    employee_code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str | None] = mapped_column(String(320))
    pod_id: Mapped[int | None] = mapped_column(ForeignKey("pods.id", ondelete="RESTRICT"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    pod: Mapped[Pod | None] = relationship(back_populates="employees", foreign_keys=[pod_id], passive_deletes="all")
    led_pod: Mapped[Pod | None] = relationship(back_populates="lead_employee", foreign_keys="Pod.lead_employee_id", uselist=False, passive_deletes="all")
    assignments: Mapped[list[Assignment]] = relationship(back_populates="employee", passive_deletes="all")
    weekly_offs: Mapped[list[WeeklyOff]] = relationship(back_populates="employee", passive_deletes="all")
    leaves: Mapped[list[Leave]] = relationship(back_populates="employee", passive_deletes="all")
    roster_entries: Mapped[list[RosterEntry]] = relationship(back_populates="employee", passive_deletes="all")
