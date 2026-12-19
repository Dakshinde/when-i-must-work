from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.employee import Employee
from app.models.pod import Pod


def list_employees(db: Session, pod_id: int | None = None, is_active: bool | None = None) -> list[Employee]:
    statement = select(Employee).options(joinedload(Employee.pod)).order_by(Employee.name, Employee.employee_code)
    if pod_id is not None:
        statement = statement.where(Employee.pod_id == pod_id)
    if is_active is not None:
        statement = statement.where(Employee.is_active.is_(is_active))
    return list(db.scalars(statement).unique().all())


def get_employee(db: Session, employee_id: int) -> Employee | None:
    return db.scalar(select(Employee).options(joinedload(Employee.pod)).where(Employee.id == employee_id))


def get_employee_by_code(db: Session, employee_code: str) -> Employee | None:
    return db.scalar(select(Employee).where(Employee.employee_code == employee_code))


def list_pods(db: Session) -> list[Pod]:
    statement = (
        select(Pod)
        .options(joinedload(Pod.lead_employee), joinedload(Pod.employees))
        .order_by(Pod.name)
    )
    return list(db.scalars(statement).unique().all())


def get_pod(db: Session, pod_id: int) -> Pod | None:
    statement = (
        select(Pod)
        .options(joinedload(Pod.lead_employee), joinedload(Pod.employees))
        .where(Pod.id == pod_id)
    )
    return db.scalar(statement)


def get_pod_by_name(db: Session, name: str) -> Pod | None:
    return db.scalar(select(Pod).where(Pod.name == name))


def get_pod_lead(db: Session, employee_id: int) -> Pod | None:
    return db.scalar(select(Pod).where(Pod.lead_employee_id == employee_id))
