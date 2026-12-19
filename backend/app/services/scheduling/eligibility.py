from datetime import date

from app.services.scheduling.availability import is_employee_available


def is_employee_eligible(
    employee,
    brand_process,
    target_date: date,
) -> bool:
    """Determine whether an employee can perform a brand-process on a date."""

    if not employee.is_active or not brand_process.is_active:
        return False

    if not is_employee_available(employee, target_date):
        return False

    return any(
        assignment.is_active
        and assignment.brand_process_id == brand_process.id
        and assignment.start_date <= target_date
        and (
            assignment.end_date is None
            or target_date <= assignment.end_date
        )
        for assignment in employee.assignments
    )
