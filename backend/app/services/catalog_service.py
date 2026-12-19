from fastapi import HTTPException
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.brand import Brand
from app.models.process import Process
from app.models.brand_process import BrandProcess
from app.models.brand_process_operating_weekday import BrandProcessOperatingWeekday
from app.repositories import catalog_repository as repository
from app.schemas.catalog import BrandCreate, BrandUpdate, ProcessCreate, ProcessUpdate, BrandProcessCreate, BrandProcessUpdate


def _brand_out(item: Brand) -> dict:
    return {"id": item.id, "name": item.name, "color": item.color, "is_active": item.is_active}


def _process_out(item: Process) -> dict:
    return {"id": item.id, "code": item.code, "name": item.name, "description": item.description, "is_active": item.is_active}


def _brand_process_out(item: BrandProcess) -> dict:
    return {
        "id": item.id, "brand_id": item.brand_id, "brand_name": item.brand.name,
        "process_id": item.process_id, "process_code": item.process.code,
        "process_name": item.process.name, "min_staff": item.min_staff,
        "is_active": item.is_active, "holiday_operating": item.holiday_operating,
        "operating_weekdays": sorted(day.weekday for day in item.operating_weekdays),
    }


def list_brands(db: Session) -> list[dict]:
    return [_brand_out(item) for item in repository.list_brands(db)]


def create_brand(db: Session, payload: BrandCreate) -> dict:
    if repository.get_brand_by_name(db, payload.name):
        raise HTTPException(status_code=409, detail="Brand name already exists.")
    item = Brand(**payload.model_dump())
    db.add(item)
    db.commit()
    return _brand_out(repository.get_brand(db, item.id))


def get_brand(db: Session, brand_id: int) -> dict:
    item = repository.get_brand(db, brand_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Brand not found.")
    return _brand_out(item)


def update_brand(db: Session, brand_id: int, payload: BrandUpdate) -> dict:
    item = repository.get_brand(db, brand_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Brand not found.")
    changes = payload.model_dump(exclude_unset=True)
    if "name" in changes:
        existing = repository.get_brand_by_name(db, changes["name"])
        if existing and existing.id != brand_id:
            raise HTTPException(status_code=409, detail="Brand name already exists.")
    for key, value in changes.items():
        setattr(item, key, value)
    db.commit()
    return _brand_out(repository.get_brand(db, brand_id))


def list_processes(db: Session) -> list[dict]:
    return [_process_out(item) for item in repository.list_processes(db)]


def create_process(db: Session, payload: ProcessCreate) -> dict:
    if repository.get_process_by_code(db, payload.code):
        raise HTTPException(status_code=409, detail="Process code already exists.")
    if repository.get_process_by_name(db, payload.name):
        raise HTTPException(status_code=409, detail="Process name already exists.")
    item = Process(**payload.model_dump())
    db.add(item)
    db.commit()
    return _process_out(repository.get_process(db, item.id))


def get_process(db: Session, process_id: int) -> dict:
    item = repository.get_process(db, process_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Process not found.")
    return _process_out(item)


def update_process(db: Session, process_id: int, payload: ProcessUpdate) -> dict:
    item = repository.get_process(db, process_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Process not found.")
    changes = payload.model_dump(exclude_unset=True)
    if "code" in changes:
        existing = repository.get_process_by_code(db, changes["code"])
        if existing and existing.id != process_id:
            raise HTTPException(status_code=409, detail="Process code already exists.")
    if "name" in changes:
        existing = repository.get_process_by_name(db, changes["name"])
        if existing and existing.id != process_id:
            raise HTTPException(status_code=409, detail="Process name already exists.")
    for key, value in changes.items():
        setattr(item, key, value)
    db.commit()
    return _process_out(repository.get_process(db, process_id))


def list_brand_processes(db: Session, brand_id: int | None = None) -> list[dict]:
    if brand_id is not None and repository.get_brand(db, brand_id) is None:
        raise HTTPException(status_code=404, detail="Brand not found.")
    return [_brand_process_out(item) for item in repository.list_brand_processes(db, brand_id)]


def create_brand_process(db: Session, payload: BrandProcessCreate) -> dict:
    if repository.get_brand(db, payload.brand_id) is None:
        raise HTTPException(status_code=404, detail="Brand not found.")
    if repository.get_process(db, payload.process_id) is None:
        raise HTTPException(status_code=404, detail="Process not found.")
    if repository.get_brand_process_pair(db, payload.brand_id, payload.process_id):
        raise HTTPException(status_code=409, detail="This brand-process configuration already exists.")
    data = payload.model_dump(exclude={"operating_weekdays"})
    item = BrandProcess(**data)
    db.add(item)
    db.flush()
    for weekday in payload.operating_weekdays:
        db.add(BrandProcessOperatingWeekday(brand_process_id=item.id, weekday=weekday))
    db.commit()
    return _brand_process_out(repository.get_brand_process(db, item.id))


def update_brand_process(db: Session, item_id: int, payload: BrandProcessUpdate) -> dict:
    item = repository.get_brand_process(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Brand-process configuration not found.")
    changes = payload.model_dump(exclude_unset=True)
    weekdays = changes.pop("operating_weekdays", None)
    for key, value in changes.items():
        setattr(item, key, value)
    if weekdays is not None:
        db.execute(delete(BrandProcessOperatingWeekday).where(BrandProcessOperatingWeekday.brand_process_id == item.id))
        db.flush()
        for weekday in weekdays:
            db.add(BrandProcessOperatingWeekday(brand_process_id=item.id, weekday=weekday))
    db.commit()
    return _brand_process_out(repository.get_brand_process(db, item_id))
