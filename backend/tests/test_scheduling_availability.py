from datetime import date
from types import SimpleNamespace

from app.services.scheduling.availability import is_employee_available


def make_employee(
    is_active=True,
    weekly_offs=(),
    leaves=(),
):
    return SimpleNamespace(
        is_active=is_active,
        weekly_offs=[
            SimpleNamespace(weekday=day) for day in weekly_offs
        ],
        leaves=leaves,
    )


def make_leave(start_date, end_date, status):
    return SimpleNamespace(
        start_date=start_date,
        end_date=end_date,
        status=status,
        blocks_availability=status == "Approved",
    )


def test_active_employee_is_available_on_normal_day():
    employee = make_employee()

    assert is_employee_available(employee, date(2026, 12, 21)) is True


def test_inactive_employee_is_unavailable():
    employee = make_employee(is_active=False)

    assert is_employee_available(employee, date(2026, 12, 21)) is False


def test_employee_is_unavailable_on_configured_weekly_off():
    employee = make_employee(weekly_offs=(6,))

    assert is_employee_available(employee, date(2026, 12, 20)) is False


def test_employee_is_available_on_non_weekly_off():
    employee = make_employee(weekly_offs=(6,))

    assert is_employee_available(employee, date(2026, 12, 21)) is True


def test_approved_leave_blocks_start_date():
    employee = make_employee(leaves=[
        make_leave(date(2026, 12, 20), date(2026, 12, 22), "Approved")
    ])

    assert is_employee_available(employee, date(2026, 12, 20)) is False


def test_approved_leave_blocks_end_date():
    employee = make_employee(leaves=[
        make_leave(date(2026, 12, 20), date(2026, 12, 22), "Approved")
    ])

    assert is_employee_available(employee, date(2026, 12, 22)) is False


def test_approved_leave_blocks_dates_inside_range():
    employee = make_employee(leaves=[
        make_leave(date(2026, 12, 20), date(2026, 12, 22), "Approved")
    ])

    assert is_employee_available(employee, date(2026, 12, 21)) is False


def test_pending_leave_does_not_block_availability():
    employee = make_employee(leaves=[
        make_leave(date(2026, 12, 20), date(2026, 12, 22), "Pending")
    ])

    assert is_employee_available(employee, date(2026, 12, 21)) is True


def test_rejected_and_cancelled_leave_do_not_block_availability():
    for status in ("Rejected", "Cancelled"):
        employee = make_employee(leaves=[
            make_leave(date(2026, 12, 20), date(2026, 12, 22), status)
        ])

        assert is_employee_available(employee, date(2026, 12, 21)) is True


def test_employee_available_outside_approved_leave_range():
    employee = make_employee(leaves=[
        make_leave(date(2026, 12, 20), date(2026, 12, 22), "Approved")
    ])

    assert is_employee_available(employee, date(2026, 12, 23)) is True
