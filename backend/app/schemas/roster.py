from typing import Literal

from pydantic import BaseModel, Field
from datetime import date


class RosterGenerationRequest(BaseModel):
    year: int = Field(gt=0, le=9999)
    month: int = Field(ge=1, le=12)


class RosterGenerationSummary(BaseModel):
    entries_created: int
    coverage_gaps: int
    hard_conflicts: int


class RosterGenerationResponse(BaseModel):
    roster_id: int
    year: int
    month: int
    version: int
    status: str
    validation_status: Literal["HAS_ISSUES", "NO_ISSUES"]
    summary: RosterGenerationSummary

class RosterValidationSummary(BaseModel):
    total_issues: int
    unresolved_errors: int
    coverage_gaps: int


class RosterValidationResponse(BaseModel):
    roster_id: int
    status: str
    validation_status: Literal["HAS_ISSUES", "NO_ISSUES"]
    summary: RosterValidationSummary

class RosterEntryUpdateRequest(BaseModel):
    employee_id: int = Field(gt=0)
    brand_process_id: int = Field(gt=0)

class RosterEntryOut(BaseModel):
    id: int
    employee_id: int
    employee_name: str
    work_date: date
    brand_process_id: int | None
    brand_name: str | None
    process_name: str | None
    status: str


class RosterIssueOut(BaseModel):
    id: int
    roster_entry_id: int | None
    issue_type: str
    severity: str
    message: str
    is_resolved: bool


class RosterDetailResponse(BaseModel):
    roster_id: int
    year: int
    month: int
    version: int
    status: str
    entries: list[RosterEntryOut]
    issues: list[RosterIssueOut]