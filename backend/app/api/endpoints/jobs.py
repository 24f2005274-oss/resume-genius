from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.api import deps
from app.models.models import User
from app.schemas.jobs_schemas import JobApplication, JobApplicationCreate, JobApplicationUpdate
from app.services import job_service

router = APIRouter()

@router.post("/", response_model=JobApplication)
def create_job(
    job_in: JobApplicationCreate,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    return job_service.create_job_application(db=db, user=current_user, job=job_in)

@router.get("/", response_model=List[JobApplication])
def read_jobs(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    return job_service.get_job_applications(db=db, user=current_user)

@router.put("/{job_id}", response_model=JobApplication)
def update_job(
    job_id: int,
    job_in: JobApplicationUpdate,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    db_job = job_service.get_job_application(db=db, user=current_user, job_id=job_id)
    if not db_job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job_service.update_job_application(db=db, db_job=db_job, job_in=job_in)

@router.delete("/{job_id}", response_model=JobApplication)
def delete_job(
    job_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    db_job = job_service.get_job_application(db=db, user=current_user, job_id=job_id)
    if not db_job:
        raise HTTPException(status_code=404, detail="Job not found")
    job_service.delete_job_application(db=db, db_job=db_job)
    return db_job
