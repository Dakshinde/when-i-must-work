from datetime import date


def is_operating_day(
    brand_process,
    target_date: date,
    public_holiday=None,
) -> bool:
    """Determine whether a brand-process operates on a given date."""

    if not brand_process.is_active:
        return False

    # A matching active public holiday follows the
    # brand-process holiday operating configuration.
    if (
        public_holiday is not None
        and public_holiday.is_active
        and public_holiday.holiday_date == target_date
    ):
        return brand_process.holiday_operating

    # Normal operating weekday rules.
    operating_weekdays = {
        item.weekday for item in brand_process.operating_weekdays
    }

    return target_date.weekday() in operating_weekdays
