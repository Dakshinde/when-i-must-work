from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.scheduling_setup import AssignmentCreate, AssignmentUpdate, AssignmentOut, WeeklyOffCreate, WeeklyOffOut, LeaveCreate, LeaveUpdate, LeaveOut, PublicHolidayCreate, PublicHolidayOut
from app.services import scheduling_setup_service as service

router = APIRouter(prefix='/api/v1', tags=['assignments & availability'])

@router.get('/assignments', response_model=list[AssignmentOut])
def list_assignments(employee_id: int | None = None, brand_process_id: int | None = None, db: Session = Depends(get_db)):
    return service.list_assignments(db, employee_id, brand_process_id)

@router.post('/assignments', response_model=AssignmentOut, status_code=status.HTTP_201_CREATED)
def create_assignment(payload: AssignmentCreate, db: Session = Depends(get_db)):
    return service.create_assignment(db, payload)

@router.patch('/assignments/{item_id}', response_model=AssignmentOut)
def update_assignment(item_id: int, payload: AssignmentUpdate, db: Session = Depends(get_db)):
    return service.update_assignment(db, item_id, payload)

@router.get('/employees/{employee_id}/weekly-offs', response_model=list[WeeklyOffOut])
def list_weekly_offs(employee_id: int, db: Session = Depends(get_db)):
    return service.list_weekly_offs(db, employee_id)

@router.post('/employees/{employee_id}/weekly-offs', response_model=WeeklyOffOut, status_code=status.HTTP_201_CREATED)
def create_weekly_off(employee_id: int, payload: WeeklyOffCreate, db: Session = Depends(get_db)):
    return service.create_weekly_off(db, employee_id, payload)

@router.delete('/employees/{employee_id}/weekly-offs/{item_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_weekly_off(employee_id: int, item_id: int, db: Session = Depends(get_db)):
    service.delete_weekly_off(db, employee_id, item_id)

@router.get('/availability-exceptions', response_model=list[LeaveOut])
def list_leaves(employee_id: int | None = None, db: Session = Depends(get_db)):
    return service.list_leaves(db, employee_id)

@router.post('/availability-exceptions', response_model=LeaveOut, status_code=status.HTTP_201_CREATED)
def create_leave(payload: LeaveCreate, db: Session = Depends(get_db)):
    return service.create_leave(db, payload)

@router.patch('/availability-exceptions/{item_id}', response_model=LeaveOut)
def update_leave(item_id: int, payload: LeaveUpdate, db: Session = Depends(get_db)):
    return service.update_leave(db, item_id, payload)

@router.get('/calendar-exceptions', response_model=list[PublicHolidayOut])
def list_holidays(db: Session = Depends(get_db)):
    return service.list_holidays(db)

@router.post('/calendar-exceptions', response_model=PublicHolidayOut, status_code=status.HTTP_201_CREATED)
def create_holiday(payload: PublicHolidayCreate, db: Session = Depends(get_db)):
    return service.create_holiday(db, payload)
