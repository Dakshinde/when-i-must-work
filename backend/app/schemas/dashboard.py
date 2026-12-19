from datetime import date

from pydantic import BaseModel, ConfigDict


class DashboardRosterSummary(BaseModel):
    id: int
    year: int
    month: int
    version: int
    status: str


class DashboardSummary(BaseModel):
    working: int = 0
    weekly_off: int = 0
    on_leave: int = 0
    public_holiday: int = 0
    unassigned: int = 0
    open_errors: int = 0
    warnings: int = 0


class DashboardAssignment(BaseModel):
    employee_id: int
    employee_code: str
    employee_name: str
    pod_name: str | None = None
    pod_lead_name: str | None = None
    status: str
    brand_process_id: int | None = None
    brand_name: str | None = None
    brand_color: str | None = None
    process_code: str | None = None
    process_name: str | None = None


class DashboardIssue(BaseModel):
    id: int
    issue_type: str
    severity: str
    message: str
    is_resolved: bool


class DashboardTodayResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    date: date
    roster: DashboardRosterSummary | None = None
    summary: DashboardSummary
    assignments: list[DashboardAssignment]
    issues: list[DashboardIssue]
