from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.workforce import EmployeeCreate, EmployeeOut, EmployeeUpdate, PodCreate, PodOut, PodUpdate
from app.services import workforce_service

router = APIRouter(prefix="/api/v1", tags=["workforce"])


@router.get("/employees", response_model=list[EmployeeOut])
def list_employees(
    pod_id: int | None = Query(default=None, gt=0),
    is_active: bool | None = None,
    db: Session = Depends(get_db),
):
    return workforce_service.list_employees(db, pod_id, is_active)


@router.post("/employees", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    return workforce_service.create_employee(db, payload)


@router.get("/employees/{employee_id}", response_model=EmployeeOut)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    return workforce_service.get_employee(db, employee_id)


@router.patch("/employees/{employee_id}", response_model=EmployeeOut)
def update_employee(employee_id: int, payload: EmployeeUpdate, db: Session = Depends(get_db)):
    return workforce_service.update_employee(db, employee_id, payload)


@router.get("/pods", response_model=list[PodOut])
def list_pods(db: Session = Depends(get_db)):
    return workforce_service.list_pods(db)


@router.post("/pods", response_model=PodOut, status_code=status.HTTP_201_CREATED)
def create_pod(payload: PodCreate, db: Session = Depends(get_db)):
    return workforce_service.create_pod(db, payload)


@router.get("/pods/{pod_id}", response_model=PodOut)
def get_pod(pod_id: int, db: Session = Depends(get_db)):
    return workforce_service.get_pod(db, pod_id)


@router.patch("/pods/{pod_id}", response_model=PodOut)
def update_pod(pod_id: int, payload: PodUpdate, db: Session = Depends(get_db)):
    return workforce_service.update_pod(db, pod_id, payload)
