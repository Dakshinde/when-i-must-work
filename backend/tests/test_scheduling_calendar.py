from datetime import date
from types import SimpleNamespace

from app.services.scheduling.calendar import is_operating_day


def make_brand_process(
    is_active=True,
    holiday_operating=False,
    weekdays=(0, 1, 2, 3, 4),
):
    return SimpleNamespace(
        is_active=is_active,
        holiday_operating=holiday_operating,
        operating_weekdays=[
            SimpleNamespace(weekday=day) for day in weekdays
        ],
    )


def make_holiday(holiday_date, is_active=True):
    return SimpleNamespace(
        holiday_date=holiday_date,
        is_active=is_active,
    )


def test_operating_on_configured_weekday():
    brand_process = make_brand_process()

    assert is_operating_day(
        brand_process, date(2026, 12, 21)
    ) is True


def test_closed_on_unconfigured_weekday():
    brand_process = make_brand_process()

    assert is_operating_day(
        brand_process, date(2026, 12, 20)
    ) is False


def test_inactive_brand_process_never_operates():
    brand_process = make_brand_process(is_active=False)

    assert is_operating_day(
        brand_process, date(2026, 12, 21)
    ) is False


def test_empty_operating_weekdays_means_closed():
    brand_process = make_brand_process(weekdays=())

    assert is_operating_day(
        brand_process, date(2026, 12, 21)
    ) is False


def test_operates_on_public_holiday_when_enabled():
    target_date = date(2026, 12, 25)
    brand_process = make_brand_process(
        holiday_operating=True,
        weekdays=(),
    )
    holiday = make_holiday(target_date)

    assert is_operating_day(
        brand_process, target_date, holiday
    ) is True


def test_closes_on_public_holiday_when_disabled():
    target_date = date(2026, 12, 25)
    brand_process = make_brand_process(
        holiday_operating=False,
        weekdays=(4,),
    )
    holiday = make_holiday(target_date)

    assert is_operating_day(
        brand_process, target_date, holiday
    ) is False


def test_inactive_holiday_uses_normal_weekday_rules():
    target_date = date(2026, 12, 25)
    brand_process = make_brand_process(weekdays=(4,))
    holiday = make_holiday(target_date, is_active=False)

    assert is_operating_day(
        brand_process, target_date, holiday
    ) is True


def test_non_matching_holiday_uses_normal_weekday_rules():
    target_date = date(2026, 12, 21)
    brand_process = make_brand_process()
    holiday = make_holiday(date(2026, 12, 25))

    assert is_operating_day(
        brand_process, target_date, holiday
    ) is True
