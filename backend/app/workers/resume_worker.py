from app.celery_worker import celery_app
from app.db.session import SessionLocal
from app.models.models import Resume, ResumeVersion, Suggestion, ResumeVersionStatus
from app.providers.factory import get_provider

@celery_app.task
def customize_resume_task(resume_id: int, job_description: str, provider_name: str, user_id: int):
    db = SessionLocal()
    try:
        resume = db.query(Resume).filter(Resume.id == resume_id, Resume.owner_id == user_id).first()
        if not resume:
            return {"error": "Resume not found"}

        # Create a new pending resume version
        new_version = ResumeVersion(
            version_name=f"Pending for: {job_description[:30]}...",
            content=resume.content,  # Start with original content
            status=ResumeVersionStatus.pending,
            resume_id=resume.id
        )
        db.add(new_version)
        db.commit()
        db.refresh(new_version)

        provider = get_provider(provider_name=provider_name)
        
        suggestions = provider.tailor_resume(
            resume_text=resume.content,
            job_description=job_description
        )

        # Save each suggestion
        for sugg in suggestions:
            db_suggestion = Suggestion(
                resume_version_id=new_version.id,
                original_text=sugg["original"],
                suggested_text=sugg["suggested"]
            )
            db.add(db_suggestion)
        
        db.commit()
        
        return {"resume_version_id": new_version.id, "message": "Suggestions generated."}
    finally:
        db.close()
