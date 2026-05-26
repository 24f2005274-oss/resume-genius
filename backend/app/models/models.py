from app.db.session import Base
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLAlchemyEnum, Text
from sqlalchemy.orm import relationship
import enum
from datetime import datetime


class UserRole(str, enum.Enum):
    user = "user"
    admin = "admin"

class SuggestionStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

class ResumeVersionStatus(str, enum.Enum):
    pending = "pending"
    finalized = "finalized"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(SQLAlchemyEnum(UserRole), default=UserRole.user)
    resumes = relationship("Resume", back_populates="owner")
    api_keys = relationship("ApiKey", back_populates="owner")


class Resume(Base):
    __tablename__ = "resumes"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    content = Column(Text)
    s3_path = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="resumes")
    versions = relationship("ResumeVersion", back_populates="resume")


class ResumeVersion(Base):
    __tablename__ = "resume_versions"
    id = Column(Integer, primary_key=True, index=True)
    version_name = Column(String, index=True)
    content = Column(Text) # This will store the FINAL content after applying suggestions
    status = Column(SQLAlchemyEnum(ResumeVersionStatus), default=ResumeVersionStatus.pending)
    resume_id = Column(Integer, ForeignKey("resumes.id"))
    resume = relationship("Resume", back_populates="versions")
    suggestions = relationship("Suggestion", back_populates="resume_version")


class Suggestion(Base):
    __tablename__ = "suggestions"
    id = Column(Integer, primary_key=True, index=True)
    resume_version_id = Column(Integer, ForeignKey("resume_versions.id"))
    resume_version = relationship("ResumeVersion", back_populates="suggestions")
    original_text = Column(Text)
    suggested_text = Column(Text)
    status = Column(SQLAlchemyEnum(SuggestionStatus), default=SuggestionStatus.pending)


class JobApplication(Base):
    __tablename__ = "job_applications"
    id = Column(Integer, primary_key=True, index=True)
    role_title = Column(String)
    company_name = Column(String)
    job_link = Column(String, nullable=True)
    status = Column(String)
    date_applied = Column(DateTime, default=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey("users.id"))


class ApiKey(Base):
    __tablename__ = "api_keys"
    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String)
    encrypted_key = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="api_keys")
