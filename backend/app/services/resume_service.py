from docx import Document
from fastapi import UploadFile
from sqlalchemy.orm import Session
from app.models.models import Resume, User
import io

def parse_docx(file: UploadFile) -> str:
    """
    Parses a .docx file and returns its text content.
    """
    # The file is already read in the endpoint, so we can just use the content
    document = Document(io.BytesIO(file.file.read()))
    text = "\n".join([para.text for para in document.paragraphs])
    return text

def save_resume(db: Session, user: User, file: UploadFile, content: str) -> Resume:
    """
    Saves the resume file and its content to the database.
    """
    # For now, we're not saving the file to a location, just the content to the DB
    db_resume = Resume(
        filename=file.filename,
        content=content,
        owner_id=user.id
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    return db_resume
