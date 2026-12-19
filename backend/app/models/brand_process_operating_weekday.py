from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.brand_process import BrandProcess


class BrandProcessOperatingWeekday(Base):
    __tablename__ = "brand_process_operating_weekdays"
    __table_args__ = (
        UniqueConstraint("brand_process_id", "weekday"),
        CheckConstraint("weekday >= 0 AND weekday <= 6", name="weekday_in_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    brand_process_id: Mapped[int] = mapped_column(ForeignKey("brand_processes.id", ondelete="RESTRICT"), nullable=False)
    weekday: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    brand_process: Mapped[BrandProcess] = relationship(back_populates="operating_weekdays", passive_deletes="all")
