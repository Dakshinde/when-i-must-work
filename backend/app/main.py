from fastapi import FastAPI

app = FastAPI(
    title="When I Must Work",
    description="Smart Workforce Roster Management System",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "When I Must Work API is running",
        "status": "healthy",
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}