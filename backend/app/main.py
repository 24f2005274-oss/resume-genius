from fastapi import FastAPI
from app.api.main import api_router
from app.core.config import settings
from app.db.session import Base, engine
from app.models.models import User, Resume, ResumeVersion, Suggestion, JobApplication, ApiKey

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Resume Genius API"}
