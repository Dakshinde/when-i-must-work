from datetime import date


def is_employee_available(employee, target_date: date) -> bool:
    """Determine whether an employee is available on a given date."""

    if not employee.is_active:
        return False

    # Check employee-specific weekly offs.
    if any(
        weekly_off.weekday == target_date.weekday()
        for weekly_off in employee.weekly_offs
    ):
        return False

    # Only approved leave blocks availability.
    for leave in employee.leaves:
        if (
            leave.blocks_availability
            and leave.start_date <= target_date <= leave.end_date
        ):
            return False

    return True
