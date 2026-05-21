from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.api import deps
from app.models.models import User, Resume, ResumeVersion
from app.services import resume_service, docx_service
from app.schemas.resume_schemas import CustomizationRequest
from app.workers.resume_worker import customize_resume_task
from celery.result import AsyncResult
from app.celery_worker import celery_app

router = APIRouter()

@router.post("/upload")
# ... (existing code)

@router.post("/customize")
# ... (existing code)

@router.get("/customize/status/{task_id}")
# ... (existing code)

@router.get("/version/{version_id}/download")
def download_resume_version(
    version_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    # First, get the resume version
    resume_version = db.query(ResumeVersion).filter(ResumeVersion.id == version_id).first()

    if not resume_version:
        raise HTTPException(status_code=404, detail="Resume version not found")

    # Check if the user owns the resume this version belongs to
    resume = db.query(Resume).filter(Resume.id == resume_version.resume_id, Resume.owner_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=403, detail="Not authorized to access this resume version")

    # Generate the docx file in memory
    file_stream = docx_service.create_docx_from_text(resume_version.content)
    
    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename=resume_v{version_id}.docx"}
    )
