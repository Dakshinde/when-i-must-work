from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models import ValidationIssue
from app.schemas.roster import (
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