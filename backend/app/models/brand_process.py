from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.brand import Brand
    from app.models.brand_process_operating_weekday import BrandProcessOperatingWeekday
    from app.models.process import Process
    from app.models.assignment import Assignment
    from app.models.roster_entry import RosterEntry


class BrandProcess(Base):
    __tablename__ = "brand_processes"
    __table_args__ = (
        UniqueConstraint("brand_id", "process_id"),
        CheckConstraint("min_staff > 0", name="min_staff_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id", ondelete="RESTRICT"), nullable=False)
    process_id: Mapped[int] = mapped_column(ForeignKey("processes.id", ondelete="RESTRICT"), nullable=False)
    min_staff: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    holiday_operating: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    brand: Mapped[Brand] = relationship(back_populates="brand_processes", passive_deletes="all")
    process: Mapped[Process] = relationship(back_populates="brand_processes", passive_deletes="all")
    operating_weekdays: Mapped[list[BrandProcessOperatingWeekday]] = relationship(back_populates="brand_process", passive_deletes="all")
    assignments: Mapped[list[Assignment]] = relationship(back_populates="brand_process", passive_deletes="all")
    roster_entries: Mapped[list[RosterEntry]] = relationship(back_populates="brand_process", passive_deletes="all")
