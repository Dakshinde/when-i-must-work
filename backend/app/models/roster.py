from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.roster_entry import RosterEntry
    from app.models.validation_issue import ValidationIssue


class Roster(Base):
    __tablename__ = "rosters"
    __table_args__ = (
        UniqueConstraint("year", "month", "version"),
        CheckConstraint("year > 0", name="year_positive"),
        CheckConstraint("month >= 1 AND month <= 12", name="month_in_range"),
        CheckConstraint("version > 0", name="version_positive"),
        CheckConstraint("status IN ('Draft', 'Validated', 'Published', 'Superseded')", name="status_valid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    month: Mapped[int] = mapped_column(Integer, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="Draft", server_default="Draft")
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    entries: Mapped[list[RosterEntry]] = relationship(back_populates="roster", passive_deletes="all")
    validation_issues: Mapped[list[ValidationIssue]] = relationship(back_populates="roster", passive_deletes="all")
