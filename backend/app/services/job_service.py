from sqlalchemy.orm import Session
from app.models.models import JobApplication, User
from app.schemas.jobs_schemas import JobApplicationCreate, JobApplicationUpdate
from typing import List

def create_job_application(db: Session, user: User, job: JobApplicationCreate) -> JobApplication:
    db_job = JobApplication(**job.dict(), owner_id=user.id)
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

def get_job_applications(db: Session, user: User) -> List[JobApplication]:
    return db.query(JobApplication).filter(JobApplication.owner_id == user.id).all()

def get_job_application(db: Session, user: User, job_id: int) -> JobApplication:
    return db.query(JobApplication).filter(JobApplication.id == job_id, JobApplication.owner_id == user.id).first()

def update_job_application(db: Session, db_job: JobApplication, job_in: JobApplicationUpdate) -> JobApplication:
    job_data = job_in.dict(exclude_unset=True)
    for key, value in job_data.items():
        setattr(db_job, key, value)
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

def delete_job_application(db: Session, db_job: JobApplication):
    db.delete(db_job)
    db.commit()
