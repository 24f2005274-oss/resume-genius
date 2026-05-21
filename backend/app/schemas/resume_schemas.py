from pydantic import BaseModel, ConfigDict
from typing import Optional
from app.models.models import SuggestionStatus

class CustomizationRequest(BaseModel):
# ... existing code ...
    resume_id: int
    job_description: str
    provider: str

class Suggestion(BaseModel):
    id: int
    original_text: str
    suggested_text: str
    status: SuggestionStatus

    model_config = ConfigDict(from_attributes=True)
