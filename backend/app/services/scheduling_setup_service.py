from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.models.employee import Employee
from app.models.brand_process import BrandProcess
from app.models.assignment import Assignment
from app.models.weekly_off import WeeklyOff
from app.models.leave import Leave
from app.models.public_holiday import PublicHoliday
from app.schemas.scheduling_setup import AssignmentCreate, AssignmentUpdate, WeeklyOffCreate, LeaveCreate, LeaveUpdate, PublicHolidayCreate


def _employee(db, employee_id):
    item = db.get(Employee, employee_id)
    if item is None: raise HTTPException(404, 'Employee not found.')
    return item

def _assignment_out(x):
    return {'id':x.id,'employee_id':x.employee_id,'employee_name':x.employee.name,'brand_process_id':x.brand_process_id,'brand_name':x.brand_process.brand.name,'process_code':x.brand_process.process.code,'process_name':x.brand_process.process.name,'start_date':x.start_date,'end_date':x.end_date,'is_active':x.is_active}
def _leave_out(x):
    return {'id':x.id,'employee_id':x.employee_id,'employee_name':x.employee.name,'start_date':x.start_date,'end_date':x.end_date,'status':x.status,'reason':x.reason}
def list_assignments(db, employee_id=None, brand_process_id=None):
    q=select(Assignment).options(joinedload(Assignment.employee),joinedload(Assignment.brand_process).joinedload(BrandProcess.brand),joinedload(Assignment.brand_process).joinedload(BrandProcess.process)).order_by(Assignment.start_date.desc(),Assignment.id)
    if employee_id is not None:q=q.where(Assignment.employee_id==employee_id)
    if brand_process_id is not None:q=q.where(Assignment.brand_process_id==brand_process_id)
    return [_assignment_out(x) for x in db.scalars(q).unique().all()]
def create_assignment(db,p):
    e=_employee(db,p.employee_id); bp=db.get(BrandProcess,p.brand_process_id)
    if not e.is_active: raise HTTPException(409,'Inactive employees cannot receive new assignments.')
    if bp is None: raise HTTPException(404,'Brand-process configuration not found.')
    if not bp.is_active: raise HTTPException(409,'Inactive brand-process configurations cannot receive assignments.')
    if db.scalar(select(Assignment).where(Assignment.employee_id==p.employee_id,Assignment.brand_process_id==p.brand_process_id,Assignment.start_date==p.start_date)): raise HTTPException(409,'An assignment with this employee, brand-process and start date already exists.')
    x=Assignment(**p.model_dump());db.add(x);db.commit();return _assignment_out(db.scalar(select(Assignment).options(joinedload(Assignment.employee),joinedload(Assignment.brand_process).joinedload(BrandProcess.brand),joinedload(Assignment.brand_process).joinedload(BrandProcess.process)).where(Assignment.id==x.id)))
def update_assignment(db,item_id,p):
    x=db.scalar(select(Assignment).options(joinedload(Assignment.employee),joinedload(Assignment.brand_process).joinedload(BrandProcess.brand),joinedload(Assignment.brand_process).joinedload(BrandProcess.process)).where(Assignment.id==item_id))
    if x is None:raise HTTPException(404,'Assignment not found.')
    for k,v in p.model_dump(exclude_unset=True).items():setattr(x,k,v)
    if x.end_date and x.end_date<x.start_date:raise HTTPException(422,'end_date cannot be earlier than start_date.')
    db.commit();return _assignment_out(x)
def list_weekly_offs(db,eid):
    _employee(db,eid);return [{'id':x.id,'employee_id':x.employee_id,'weekday':x.weekday} for x in db.scalars(select(WeeklyOff).where(WeeklyOff.employee_id==eid).order_by(WeeklyOff.weekday)).all()]
def create_weekly_off(db,eid,p):
    _employee(db,eid)
    if db.scalar(select(WeeklyOff).where(WeeklyOff.employee_id==eid,WeeklyOff.weekday==p.weekday)):raise HTTPException(409,'This weekly off already exists for the employee.')
    x=WeeklyOff(employee_id=eid,weekday=p.weekday);db.add(x);db.commit();db.refresh(x);return {'id':x.id,'employee_id':eid,'weekday':x.weekday}
def delete_weekly_off(db,eid,item_id):
    x=db.get(WeeklyOff,item_id)
    if x is None or x.employee_id!=eid:raise HTTPException(404,'Weekly off not found.')
    db.delete(x);db.commit()
def list_leaves(db,eid=None):
    q=select(Leave).options(joinedload(Leave.employee)).order_by(Leave.start_date.desc(),Leave.id)
    if eid is not None:q=q.where(Leave.employee_id==eid)
    return [_leave_out(x) for x in db.scalars(q).unique().all()]
def create_leave(db,p):
    _employee(db,p.employee_id);x=Leave(**p.model_dump());db.add(x);db.commit()
    return _leave_out(db.scalar(select(Leave).options(joinedload(Leave.employee)).where(Leave.id==x.id)))
def update_leave(db,item_id,p):
    x=db.scalar(select(Leave).options(joinedload(Leave.employee)).where(Leave.id==item_id))
    if x is None:raise HTTPException(404,'Availability exception not found.')
    changes=p.model_dump(exclude_unset=True)
    if changes.get('status') not in (None,'Pending','Approved','Rejected','Cancelled'):raise HTTPException(422,'Invalid leave status.')
    for k,v in changes.items():setattr(x,k,v)
    if x.end_date<x.start_date:raise HTTPException(422,'end_date cannot be earlier than start_date.')
    db.commit();return _leave_out(x)
def list_holidays(db):
    return list(db.scalars(select(PublicHoliday).order_by(PublicHoliday.holiday_date)).all())
def create_holiday(db,p):
    if db.scalar(select(PublicHoliday).where(PublicHoliday.holiday_date==p.holiday_date)):raise HTTPException(409,'A public holiday already exists on this date.')
    x=PublicHoliday(**p.model_dump());db.add(x);db.commit();db.refresh(x);return x
