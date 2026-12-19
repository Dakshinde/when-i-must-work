from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.brand import Brand
from app.models.process import Process
from app.models.brand_process import BrandProcess


def list_brands(db: Session) -> list[Brand]:
    return list(db.scalars(select(Brand).order_by(Brand.name)).all())


def get_brand(db: Session, brand_id: int) -> Brand | None:
    return db.get(Brand, brand_id)


def get_brand_by_name(db: Session, name: str) -> Brand | None:
    return db.scalar(select(Brand).where(Brand.name == name))


def list_processes(db: Session) -> list[Process]:
    return list(db.scalars(select(Process).order_by(Process.name)).all())


def get_process(db: Session, process_id: int) -> Process | None:
    return db.get(Process, process_id)


def get_process_by_code(db: Session, code: str) -> Process | None:
    return db.scalar(select(Process).where(Process.code == code))


def get_process_by_name(db: Session, name: str) -> Process | None:
    return db.scalar(select(Process).where(Process.name == name))


def list_brand_processes(db: Session, brand_id: int | None = None) -> list[BrandProcess]:
    statement = (
        select(BrandProcess)
        .options(joinedload(BrandProcess.brand), joinedload(BrandProcess.process), selectinload(BrandProcess.operating_weekdays))
        .order_by(BrandProcess.brand_id, BrandProcess.process_id)
    )
    if brand_id is not None:
        statement = statement.where(BrandProcess.brand_id == brand_id)
    return list(db.scalars(statement).unique().all())


def get_brand_process(db: Session, item_id: int) -> BrandProcess | None:
    statement = (
        select(BrandProcess)
        .options(joinedload(BrandProcess.brand), joinedload(BrandProcess.process), selectinload(BrandProcess.operating_weekdays))
        .where(BrandProcess.id == item_id)
    )
    return db.scalar(statement)


def get_brand_process_pair(db: Session, brand_id: int, process_id: int) -> BrandProcess | None:
    return db.scalar(select(BrandProcess).where(BrandProcess.brand_id == brand_id, BrandProcess.process_id == process_id))
