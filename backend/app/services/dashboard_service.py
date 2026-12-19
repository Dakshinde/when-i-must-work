from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.repositories.dashboard_repository import (
    get_latest_published_roster,
    get_roster_entries_for_date,
    get_unresolved_issues,
)

DISPLAY_TIMEZONE = ZoneInfo("Asia/Kolkata")

ENTRY_STATUS_LABELS = {
    "Assigned": "Working",
    "Weekly Off": "Weekly Off",
    "Planned Leave": "On Leave",
    "Public Holiday": "Public Holiday",
    "Unassigned": "Unassigned",
}


def _empty_summary() -> dict[str, int]:
    return {
        "working": 0,
        "weekly_off": 0,
        "on_leave": 0,
        "public_holiday": 0,
        "unassigned": 0,
        "open_errors": 0,
        "warnings": 0,
    }


def _serialize_entry(entry) -> dict:
    employee = entry.employee
    pod = employee.pod
    brand_process = entry.brand_process
    brand = brand_process.brand if brand_process else None
    process = brand_process.process if brand_process else None

    return {
        "employee_id": employee.id,
        "employee_code": employee.employee_code,
        "employee_name": employee.name,
        "pod_name": pod.name if pod else None,
        "pod_lead_name": pod.lead_employee.name if pod and pod.lead_employee else None,
        "status": ENTRY_STATUS_LABELS[entry.status],
        "brand_process_id": brand_process.id if brand_process else None,
        "brand_name": brand.name if brand else None,
        "brand_color": brand.color if brand else None,
        "process_code": process.code if process else None,
        "process_name": process.name if process else None,
    }


def get_today_dashboard(db: Session, requested_date: date | None = None) -> dict:
    target_date = requested_date or datetime.now(DISPLAY_TIMEZONE).date()
    roster = get_latest_published_roster(
        db,
        year=target_date.year,
        month=target_date.month,
    )

    if roster is None:
        return {
            "date": target_date,
            "roster": None,
            "summary": _empty_summary(),
            "assignments": [],
            "issues": [],
        }

    entries = get_roster_entries_for_date(
        db,
        roster_id=roster.id,
        work_date=target_date,
    )
    issues = get_unresolved_issues(db, roster_id=roster.id)

    assignments = [_serialize_entry(entry) for entry in entries]
    summary = _empty_summary()

    status_to_counter = {
        "Working": "working",
        "Weekly Off": "weekly_off",
        "On Leave": "on_leave",
        "Public Holiday": "public_holiday",
        "Unassigned": "unassigned",
    }
    for assignment in assignments:
        summary[status_to_counter[assignment["status"]]] += 1

    serialized_issues = []
    for issue in issues:
        if issue.severity == "Error":
            summary["open_errors"] += 1
        elif issue.severity == "Warning":
            summary["warnings"] += 1

        serialized_issues.append(
            {
                "id": issue.id,
                "issue_type": issue.issue_type,
                "severity": issue.severity,
                "message": issue.message,
                "is_resolved": issue.is_resolved,
            }
        )

    return {
        "date": target_date,
        "roster": {
            "id": roster.id,
            "year": roster.year,
            "month": roster.month,
            "version": roster.version,
            "status": roster.status,
        },
        "summary": summary,
        "assignments": assignments,
        "issues": serialized_issues,
    }
