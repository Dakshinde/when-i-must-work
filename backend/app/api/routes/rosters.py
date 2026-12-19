from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models import (
    BrandProcess,
    Employee,
    Roster,
    RosterEntry,
    ValidationIssue,
)
from app.schemas.roster import (
    RosterEntryUpdateRequest,
    RosterGenerationRequest,
    RosterGenerationResponse,
    RosterValidationResponse,
    RosterValidationSummary,
)
from app.services.scheduling.roster_generation import (
    PublishedRosterError,
    RosterGenerationInProgressError,
    generate_monthly_roster,
)
from app.services.scheduling.roster_validation import (
    RosterNotValidatableError,
    validate_roster,
)
from datetime import datetime, timezone

router = APIRouter(prefix="/api/v1/rosters", tags=["rosters"])


@router.post(
    "/generate",
    response_model=RosterGenerationResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_roster(
    payload: RosterGenerationRequest,
    db: Session = Depends(get_db),
) -> RosterGenerationResponse:
    try:
        roster = generate_monthly_roster(
            db, year=payload.year, month=payload.month
        )
    except PublishedRosterError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except RosterGenerationInProgressError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    coverage_gaps = sum(
        issue.issue_type == "COVERAGE_GAP" and not issue.is_resolved
        for issue in roster.validation_issues
    )

    return RosterGenerationResponse(
        roster_id=roster.id,
        year=roster.year,
        month=roster.month,
        version=roster.version,
        status=roster.status,
        validation_status="HAS_ISSUES" if coverage_gaps else "NO_ISSUES",
        summary={
            "entries_created": len(roster.entries),
            "coverage_gaps": coverage_gaps,
            "hard_conflicts": 0,
        },
    )


@router.post(
    "/{roster_id}/validate",
    response_model=RosterValidationResponse,
    status_code=status.HTTP_200_OK,
)
def validate_roster_endpoint(
    roster_id: int,
    db: Session = Depends(get_db),
) -> RosterValidationResponse:
    try:
        roster = validate_roster(db, roster_id=roster_id)
        db.commit()
    except LookupError as error:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(error)) from error
    except RosterNotValidatableError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(error)) from error

    issues = db.scalars(
        select(ValidationIssue).where(
            ValidationIssue.roster_id == roster_id
        )
    ).all()

    unresolved_errors = sum(
        issue.severity == "Error" and not issue.is_resolved
        for issue in issues
    )

    coverage_gaps = sum(
        issue.issue_type == "COVERAGE_GAP" and not issue.is_resolved
        for issue in issues
    )

    return RosterValidationResponse(
        roster_id=roster.id,
        status=roster.status,
        validation_status=(
            "HAS_ISSUES" if unresolved_errors else "NO_ISSUES"
        ),
        summary=RosterValidationSummary(
            total_issues=len(issues),
            unresolved_errors=unresolved_errors,
            coverage_gaps=coverage_gaps,
        ),
    )


@router.patch(
    "/{roster_id}/entries/{entry_id}",
    status_code=status.HTTP_200_OK,
)
def update_roster_entry(
    roster_id: int,
    entry_id: int,
    payload: RosterEntryUpdateRequest,
    db: Session = Depends(get_db),
):
    entry = db.scalar(
        select(RosterEntry).where(
            RosterEntry.id == entry_id,
            RosterEntry.roster_id == roster_id,
        )
    )

    if entry is None:
        raise HTTPException(
            status_code=404,
            detail="Roster entry not found.",
        )

    roster = db.get(Roster, roster_id)

    if roster.status in {"Published", "Superseded"}:
        raise HTTPException(
            status_code=409,
            detail="Published or superseded rosters cannot be edited.",
    )

    employee = db.get(Employee, payload.employee_id)
    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found.",
        )

    brand_process = db.get(BrandProcess, payload.brand_process_id)
    if brand_process is None:
        raise HTTPException(
            status_code=404,
            detail="Brand process not found.",
        )


    duplicate = db.scalar(
        select(RosterEntry).where(
            RosterEntry.roster_id == roster_id,
            RosterEntry.employee_id == payload.employee_id,
            RosterEntry.work_date == entry.work_date,
            RosterEntry.id != entry_id,
        )
    )

    if duplicate is not None:
        raise HTTPException(
            status_code=409,
            detail="Employee already has an entry on this date.",
        )

    entry.employee_id = payload.employee_id
    entry.brand_process_id = payload.brand_process_id
    entry.status = "Assigned"

    roster.status = "Draft"

    try:
        db.commit()
        db.refresh(entry)
        db.refresh(roster)
    except Exception:
        db.rollback()
        raise

    return {
        "entry_id": entry.id,
        "roster_id": roster.id,
        "employee_id": entry.employee_id,
        "brand_process_id": entry.brand_process_id,
        "work_date": entry.work_date,
        "status": entry.status,
        "roster_status": roster.status,
    }

@router.post(
    "/{roster_id}/publish",
    status_code=status.HTTP_200_OK,
)
def publish_roster(
    roster_id: int,
    db: Session = Depends(get_db),
):
    roster = db.get(Roster, roster_id)

    if roster is None:
        raise HTTPException(
            status_code=404,
            detail="Roster not found.",
        )

    if roster.status != "Validated":
        raise HTTPException(
            status_code=409,
            detail="Only validated rosters can be published.",
        )

    unresolved_error = db.scalar(
        select(ValidationIssue.id).where(
            ValidationIssue.roster_id == roster_id,
            ValidationIssue.severity == "Error",
            ValidationIssue.is_resolved.is_(False),
        ).limit(1)
    )

    if unresolved_error is not None:
        raise HTTPException(
            status_code=409,
            detail="Roster contains unresolved validation errors.",
        )

    roster.status = "Published"
    roster.published_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(roster)
    except Exception:
        db.rollback()
        raise

    return {
        "roster_id": roster.id,
        "year": roster.year,
        "month": roster.month,
        "version": roster.version,
        "status": roster.status,
        "published_at": roster.published_at,
    }