from ..base import AIProvider
from typing import List, Dict
import openai
import json

class OpenAIProvider(AIProvider):
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)

    def tailor_resume(self, resume_text: str, job_description: str) -> List[Dict[str, str]]:
        prompt = self._create_prompt(resume_text, job_description)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo-1106", # This model is good at returning JSON
                messages=[
                    {"role": "system", "content": "You are a helpful assistant designed to output JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            response_text = response.choices[0].message.content
            suggestions = self._parse_response(response_text)
            return suggestions

        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            return []

    def _create_prompt(self, resume_text: str, job_description: str) -> str:
        return f"""
        Analyze the following resume and job description. Your task is to provide specific, actionable suggestions to tailor the resume to the job description.

        Return a single JSON object with a key "suggestions" which contains an array of objects. Each object in the array should have two keys: "original" and "suggested".
        - "original": The exact phrase or sentence from the resume to be replaced.
        - "suggested": The improved phrase or sentence that is more aligned with the job description.

        Focus on incorporating keywords from the job description, quantifying achievements, and using stronger action verbs. Only return the JSON object.

        Resume:
        ---
        {resume_text}
        ---

        Job Description:
        ---
        {job_description}
        ---
        """

    def _parse_response(self, response_text: str) -> List[Dict[str, str]]:
        try:
            data = json.loads(response_text)
            return data.get("suggestions", [])
        except json.JSONDecodeError:
            return []

    def generate_cover_letter(self, resume_text: str, job_description: str) -> str:
        # To be implemented
        return "Mock OpenAI cover letter"

    def predict_interview_questions(self, job_description: str) -> list[str]:
        # To be implemented
        return ["Mock OpenAI interview question"]
