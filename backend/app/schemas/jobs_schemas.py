from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class JobApplicationBase(BaseModel):
    company_name: str
    role_title: str
    job_link: Optional[str] = None
    status: str

class JobApplicationCreate(JobApplicationBase):
    pass

class JobApplicationUpdate(JobApplicationBase):
    pass

class JobApplication(JobApplicationBase):
    id: int
    owner_id: int
    date_applied: datetime

    model_config = ConfigDict(from_attributes=True)
