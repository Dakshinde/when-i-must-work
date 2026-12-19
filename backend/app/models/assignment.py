from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.brand_process import BrandProcess
    from app.models.employee import Employee


class Assignment(Base):
    """An employee's dated assignment; start and end dates are inclusive."""

    __tablename__ = "assignments"
    __table_args__ = (
        UniqueConstraint("employee_id", "brand_process_id", "start_date"),
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="date_range_valid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id", ondelete="RESTRICT"), nullable=False)
    brand_process_id: Mapped[int] = mapped_column(ForeignKey("brand_processes.id", ondelete="RESTRICT"), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    employee: Mapped[Employee] = relationship(back_populates="assignments", passive_deletes="all")
    brand_process: Mapped[BrandProcess] = relationship(back_populates="assignments", passive_deletes="all")
