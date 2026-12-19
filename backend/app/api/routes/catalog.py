from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.catalog import BrandCreate, BrandOut, BrandUpdate, ProcessCreate, ProcessOut, ProcessUpdate, BrandProcessCreate, BrandProcessOut, BrandProcessUpdate
from app.services import catalog_service

router = APIRouter(prefix="/api/v1", tags=["catalog"])


@router.get("/brands", response_model=list[BrandOut])
def list_brands(db: Session = Depends(get_db)):
    return catalog_service.list_brands(db)


@router.post("/brands", response_model=BrandOut, status_code=status.HTTP_201_CREATED)
def create_brand(payload: BrandCreate, db: Session = Depends(get_db)):
    return catalog_service.create_brand(db, payload)


@router.get("/brands/{brand_id}", response_model=BrandOut)
def get_brand(brand_id: int, db: Session = Depends(get_db)):
    return catalog_service.get_brand(db, brand_id)


@router.patch("/brands/{brand_id}", response_model=BrandOut)
def update_brand(brand_id: int, payload: BrandUpdate, db: Session = Depends(get_db)):
    return catalog_service.update_brand(db, brand_id, payload)


@router.get("/processes", response_model=list[ProcessOut])
def list_processes(db: Session = Depends(get_db)):
    return catalog_service.list_processes(db)


@router.post("/processes", response_model=ProcessOut, status_code=status.HTTP_201_CREATED)
def create_process(payload: ProcessCreate, db: Session = Depends(get_db)):
    return catalog_service.create_process(db, payload)


@router.get("/processes/{process_id}", response_model=ProcessOut)
def get_process(process_id: int, db: Session = Depends(get_db)):
    return catalog_service.get_process(db, process_id)


@router.patch("/processes/{process_id}", response_model=ProcessOut)
def update_process(process_id: int, payload: ProcessUpdate, db: Session = Depends(get_db)):
    return catalog_service.update_process(db, process_id, payload)


@router.get("/brand-processes", response_model=list[BrandProcessOut])
def list_brand_processes(brand_id: int | None = Query(default=None, gt=0), db: Session = Depends(get_db)):
    return catalog_service.list_brand_processes(db, brand_id)


@router.post("/brand-processes", response_model=BrandProcessOut, status_code=status.HTTP_201_CREATED)
def create_brand_process(payload: BrandProcessCreate, db: Session = Depends(get_db)):
    return catalog_service.create_brand_process(db, payload)


@router.patch("/brand-processes/{item_id}", response_model=BrandProcessOut)
def update_brand_process(item_id: int, payload: BrandProcessUpdate, db: Session = Depends(get_db)):
    return catalog_service.update_brand_process(db, item_id, payload)
