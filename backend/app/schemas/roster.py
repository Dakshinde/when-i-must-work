from typing import Literal

from pydantic import BaseModel, Field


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