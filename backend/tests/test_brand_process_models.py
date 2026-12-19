import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import configure_mappers

from app.models import Brand, BrandProcess, BrandProcessOperatingWeekday, Process
from uuid import uuid4

def create_brand_process(session, suffix="one", min_staff=2):
    brand = Brand(name=f"Brand {suffix}", color="#1A2B3C")
    process = Process(code=f"P-{suffix}", name=f"Process {suffix}")
    session.add_all([brand, process])
    session.flush()
    brand_process = BrandProcess(brand=brand, process=process, min_staff=min_staff)
    session.add(brand_process)
    session.flush()
    return brand, process, brand_process


def test_brand_creation_uniqueness_and_deactivation(db_session):
    brand = Brand(name="boAt", color="#1D4ED8")
    db_session.add(brand)
    db_session.flush()
    brand.is_active = False
    db_session.flush()

    assert db_session.get(Brand, brand.id).is_active is False
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Brand(name="boAt"))
            db_session.flush()


def test_process_codes_are_unique_and_future_codes_are_allowed(db_session):
    unique_code = f"TEST-{uuid4().hex[:8].upper()}"

    unique_name = f"Customer Support {uuid4().hex[:8].upper()}" 
    process = Process(code=unique_code, name=unique_name)
    db_session.add(process)
    db_session.flush()

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(Process(code=unique_code, name="Duplicate Code"))
            db_session.flush()

    future_code = f"FUTURE-{uuid4().hex[:8].upper()}"
    future_name = f"Identity Verification {uuid4().hex[:8].upper()}"
    future_process = Process(code=future_code, name=future_name)
    db_session.add(future_process)
    db_session.flush()

    assert db_session.get(Process, future_process.id).code == future_code


def test_brand_process_constraints_and_relationships(db_session):
    brand, process, association = create_brand_process(db_session)
    configure_mappers()
    assert association.brand is brand
    assert association.process is process
    assert association in brand.brand_processes
    assert association in process.brand_processes

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(BrandProcess(brand_id=brand.id, process_id=process.id, min_staff=1))
            db_session.flush()

    for index, minimum in enumerate((0, -1)):
        with pytest.raises(IntegrityError):
            with db_session.begin_nested():
                other_brand = Brand(name=f"Invalid Staff Brand {index}")
                other_process = Process(code=f"X-{index}", name=f"Invalid Staff Process {index}")
                db_session.add_all([other_brand, other_process])
                db_session.flush()
                db_session.add(BrandProcess(brand=other_brand, process=other_process, min_staff=minimum))
                db_session.flush()


def test_brand_process_rejects_invalid_foreign_keys(db_session):
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(BrandProcess(brand_id=99999, process_id=99999, min_staff=1))
            db_session.flush()


def test_operating_weekdays_are_unique_valid_and_specific_to_each_pair(db_session):
    _, _, first = create_brand_process(db_session, "calendar-a")
    _, _, second = create_brand_process(db_session, "calendar-b")
    first_days = [BrandProcessOperatingWeekday(brand_process=first, weekday=day) for day in (0, 2)]
    second_day = BrandProcessOperatingWeekday(brand_process=second, weekday=5)
    db_session.add_all([*first_days, second_day])
    db_session.flush()

    assert [entry.weekday for entry in first.operating_weekdays] == [0, 2]
    assert [entry.weekday for entry in second.operating_weekdays] == [5]

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(BrandProcessOperatingWeekday(brand_process_id=first.id, weekday=2))
            db_session.flush()

    for weekday in (-1, 7):
        with pytest.raises(IntegrityError):
            with db_session.begin_nested():
                db_session.add(BrandProcessOperatingWeekday(brand_process_id=first.id, weekday=weekday))
                db_session.flush()


def test_empty_operating_calendar_is_allowed(db_session):
    _, _, brand_process = create_brand_process(db_session, "empty")
    assert brand_process.operating_weekdays == []
