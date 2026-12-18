from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.database import get_db

app = FastAPI(
    title="When I Must Work",
    description="Smart Workforce Roster Management System",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"message": "When I Must Work API is running"}


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "status": "healthy",
        "database": "connected"
    }