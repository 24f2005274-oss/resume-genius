from abc import ABC, abstractmethod
from typing import List, Dict

class AIProvider(ABC):
    @abstractmethod
    def tailor_resume(self, resume_text: str, job_description: str) -> List[Dict[str, str]]:
        """
        Returns a list of suggestion dictionaries.
        Each dictionary should have 'original' and 'suggested' keys.
        """
        pass

    @abstractmethod
    def generate_cover_letter(self, resume_text: str, job_description: str) -> str:
# ... existing code ...
        pass

    @abstractmethod
    def predict_interview_questions(self, job_description: str) -> list[str]:
        pass
