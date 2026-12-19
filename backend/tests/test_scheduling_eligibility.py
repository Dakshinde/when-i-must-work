from datetime import date
from types import SimpleNamespace

from app.services.scheduling.eligibility import is_employee_eligible


TARGET_DATE = date(2026, 12, 21)


def make_assignment(
    brand_process_id=10,
    start_date=date(2026, 12, 1),
    end_date=None,
    is_active=True,
):
    return SimpleNamespace(
        brand_process_id=brand_process_id,
        start_date=start_date,
        end_date=end_date,
        is_active=is_active,
    )


def make_employee(
    is_active=True,
    assignments=(),
    weekly_offs=(),
    leaves=(),
):
    return SimpleNamespace(
        is_active=is_active,
        assignments=list(assignments),
        weekly_offs=[
            SimpleNamespace(weekday=day) for day in weekly_offs
        ],
        leaves=list(leaves),
    )


def make_brand_process(id=10, is_active=True):
    return SimpleNamespace(id=id, is_active=is_active)


def test_employee_with_valid_assignment_is_eligible():
    employee = make_employee(assignments=[make_assignment()])

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is True


def test_inactive_employee_is_not_eligible():
    employee = make_employee(
        is_active=False,
        assignments=[make_assignment()],
    )

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False


def test_inactive_brand_process_is_not_eligible():
    employee = make_employee(assignments=[make_assignment()])

    assert is_employee_eligible(
        employee, make_brand_process(is_active=False), TARGET_DATE
    ) is False


def test_assignment_for_different_brand_process_is_not_eligible():
    employee = make_employee(assignments=[
        make_assignment(brand_process_id=20)
    ])

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False


def test_assignment_start_date_is_inclusive():
    employee = make_employee(assignments=[
        make_assignment(start_date=TARGET_DATE)
    ])

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is True


def test_assignment_end_date_is_inclusive():
    employee = make_employee(assignments=[
        make_assignment(end_date=TARGET_DATE)
    ])

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is True


def test_assignment_before_start_date_is_not_eligible():
    employee = make_employee(assignments=[
        make_assignment(start_date=date(2026, 12, 22))
    ])

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False


def test_assignment_after_end_date_is_not_eligible():
    employee = make_employee(assignments=[
        make_assignment(end_date=date(2026, 12, 20))
    ])

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False


def test_inactive_assignment_is_not_eligible():
    employee = make_employee(assignments=[
        make_assignment(is_active=False)
    ])

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False


def test_employee_on_weekly_off_is_not_eligible():
    employee = make_employee(
        assignments=[make_assignment()],
        weekly_offs=(0,),
    )

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False


def test_employee_on_approved_leave_is_not_eligible():
    leave = SimpleNamespace(
        start_date=date(2026, 12, 20),
        end_date=date(2026, 12, 22),
        blocks_availability=True,
    )
    employee = make_employee(
        assignments=[make_assignment()],
        leaves=[leave],
    )

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False


def test_employee_with_no_assignments_is_not_eligible():
    employee = make_employee()

    assert is_employee_eligible(
        employee, make_brand_process(), TARGET_DATE
    ) is False
