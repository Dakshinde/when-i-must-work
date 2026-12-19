from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.pod import Pod
from app.repositories import workforce_repository as repository
from app.schemas.workforce import EmployeeCreate, EmployeeUpdate, PodCreate, PodUpdate


def _employee_out(employee: Employee) -> dict:
    return {
        "id": employee.id,
        "employee_code": employee.employee_code,
        "name": employee.name,
        "email": employee.email,
        "pod_id": employee.pod_id,
        "pod_name": employee.pod.name if employee.pod else None,
        "is_active": employee.is_active,
    }


def _pod_out(pod: Pod) -> dict:
    return {
        "id": pod.id,
        "name": pod.name,
        "lead_employee_id": pod.lead_employee_id,
        "lead_employee_name": pod.lead_employee.name,
        "employee_count": len(pod.employees),
        "is_active": pod.is_active,
    }


def list_employees(db: Session, pod_id: int | None, is_active: bool | None) -> list[dict]:
    if pod_id is not None and db.get(Pod, pod_id) is None:
        raise HTTPException(status_code=404, detail="Pod not found.")
    return [_employee_out(item) for item in repository.list_employees(db, pod_id, is_active)]


def create_employee(db: Session, payload: EmployeeCreate) -> dict:
    if repository.get_employee_by_code(db, payload.employee_code):
        raise HTTPException(status_code=409, detail="Employee code already exists.")
    if payload.pod_id is not None and db.get(Pod, payload.pod_id) is None:
        raise HTTPException(status_code=404, detail="Pod not found.")

    employee = Employee(**payload.model_dump())
    db.add(employee)
    db.commit()
    return _employee_out(repository.get_employee(db, employee.id))


def get_employee(db: Session, employee_id: int) -> dict:
    employee = repository.get_employee(db, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return _employee_out(employee)


def update_employee(db: Session, employee_id: int, payload: EmployeeUpdate) -> dict:
    employee = repository.get_employee(db, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found.")

    changes = payload.model_dump(exclude_unset=True)
    next_pod_id = changes.get("pod_id", employee.pod_id)
    next_is_active = changes.get("is_active", employee.is_active)

    if next_pod_id is not None and db.get(Pod, next_pod_id) is None:
        raise HTTPException(status_code=404, detail="Pod not found.")
    if next_is_active and next_pod_id is None:
        raise HTTPException(status_code=422, detail="An active employee must belong to a pod.")
    led_pod = repository.get_pod_lead(db, employee_id)
    if next_pod_id != employee.pod_id and led_pod:
        raise HTTPException(status_code=409, detail="A pod lead cannot be moved. Reassign pod leadership first.")
    if next_is_active is False and led_pod:
        raise HTTPException(status_code=409, detail="A pod lead cannot be deactivated. Reassign pod leadership first.")

    for field, value in changes.items():
        setattr(employee, field, value)
    db.commit()
    return _employee_out(repository.get_employee(db, employee_id))


def list_pods(db: Session) -> list[dict]:
    return [_pod_out(item) for item in repository.list_pods(db)]


def create_pod(db: Session, payload: PodCreate) -> dict:
    if repository.get_pod_by_name(db, payload.name):
        raise HTTPException(status_code=409, detail="Pod name already exists.")

    lead = repository.get_employee(db, payload.lead_employee_id)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead employee not found.")
    if lead.pod_id is not None:
        raise HTTPException(status_code=409, detail="Lead employee already belongs to a pod.")
    if repository.get_pod_lead(db, lead.id):
        raise HTTPException(status_code=409, detail="Employee already leads another pod.")

    pod = Pod(name=payload.name, lead_employee_id=lead.id, is_active=payload.is_active)
    db.add(pod)
    db.flush()
    lead.pod_id = pod.id
    lead.is_active = True
    db.commit()
    return _pod_out(repository.get_pod(db, pod.id))


def get_pod(db: Session, pod_id: int) -> dict:
    pod = repository.get_pod(db, pod_id)
    if pod is None:
        raise HTTPException(status_code=404, detail="Pod not found.")
    return _pod_out(pod)


def update_pod(db: Session, pod_id: int, payload: PodUpdate) -> dict:
    pod = repository.get_pod(db, pod_id)
    if pod is None:
        raise HTTPException(status_code=404, detail="Pod not found.")

    changes = payload.model_dump(exclude_unset=True)
    if "name" in changes:
        existing = repository.get_pod_by_name(db, changes["name"])
        if existing is not None and existing.id != pod_id:
            raise HTTPException(status_code=409, detail="Pod name already exists.")
    if "lead_employee_id" in changes:
        if changes["lead_employee_id"] is None:
            raise HTTPException(status_code=422, detail="A pod must have a lead employee.")
        new_lead = repository.get_employee(db, changes["lead_employee_id"])
        if new_lead is None:
            raise HTTPException(status_code=404, detail="Lead employee not found.")
        if new_lead.pod_id != pod_id:
            raise HTTPException(status_code=422, detail="The pod lead must already belong to this pod.")
        if repository.get_pod_lead(db, new_lead.id) and new_lead.id != pod.lead_employee_id:
            raise HTTPException(status_code=409, detail="Employee already leads another pod.")

    for field, value in changes.items():
        setattr(pod, field, value)
    db.commit()
    return _pod_out(repository.get_pod(db, pod_id))
