from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.roster import RosterGenerationRequest, RosterGenerationResponse
from app.services.scheduling.roster_generation import (
    PublishedRosterError,
    RosterGenerationInProgressError,
    generate_monthly_roster,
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
