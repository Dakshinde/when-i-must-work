from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.employee import Employee


class Pod(Base):
    __tablename__ = "pods"
    __table_args__ = (
        UniqueConstraint("lead_employee_id"),
        ForeignKeyConstraint(
            ["lead_employee_id", "id"],
            ["employees.id", "employees.pod_id"],
            name="fk_pods_lead_employee_id_pod_id_employees",
            deferrable=True,
            initially="DEFERRED",
            ondelete="RESTRICT",
            use_alter=True,
        ),
        CheckConstraint("length(trim(name)) > 0", name="name_not_blank"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    lead_employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id", ondelete="RESTRICT", use_alter=True), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    employees: Mapped[list[Employee]] = relationship(back_populates="pod", foreign_keys="Employee.pod_id", passive_deletes="all")
    lead_employee: Mapped[Employee] = relationship(back_populates="led_pod", foreign_keys=[lead_employee_id], uselist=False, passive_deletes="all")
