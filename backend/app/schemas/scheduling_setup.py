from datetime import date
from pydantic import BaseModel, ConfigDict, Field, model_validator

class AssignmentCreate(BaseModel):
    employee_id: int = Field(gt=0)
    brand_process_id: int = Field(gt=0)
    start_date: date
    end_date: date | None = None
    is_active: bool = True
    @model_validator(mode='after')
    def valid_range(self):
        if self.end_date and self.end_date < self.start_date:
            raise ValueError('end_date cannot be earlier than start_date.')
        return self

class AssignmentUpdate(BaseModel):
    end_date: date | None = None
    is_active: bool | None = None

class AssignmentOut(BaseModel):
    id: int
    employee_id: int
    employee_name: str
    brand_process_id: int
    brand_name: str
    process_code: str
    process_name: str
    start_date: date
    end_date: date | None
    is_active: bool

class WeeklyOffCreate(BaseModel):
    weekday: int = Field(ge=0, le=6)

class WeeklyOffOut(BaseModel):
    id: int
    employee_id: int
    weekday: int

class LeaveCreate(BaseModel):
    employee_id: int = Field(gt=0)
    start_date: date
    end_date: date
    status: str = 'Pending'
    reason: str | None = None
    @model_validator(mode='after')
    def valid_leave(self):
        if self.end_date < self.start_date: raise ValueError('end_date cannot be earlier than start_date.')
        if self.status not in {'Pending','Approved','Rejected','Cancelled'}: raise ValueError('Invalid leave status.')
        return self

class LeaveUpdate(BaseModel):
    start_date: date | None = None
    end_date: date | None = None
    status: str | None = None
    reason: str | None = None

class LeaveOut(BaseModel):
    id: int
    employee_id: int
    employee_name: str
    start_date: date
    end_date: date
    status: str
    reason: str | None

class PublicHolidayCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    holiday_date: date
    is_active: bool = True

class PublicHolidayOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    holiday_date: date
    is_active: bool
