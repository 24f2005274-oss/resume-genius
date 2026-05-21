from ..base import AIProvider
from typing import List, Dict
import anthropic
import json

class ClaudeProvider(AIProvider):
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def tailor_resume(self, resume_text: str, job_description: str) -> List[Dict[str, str]]:
        prompt = self._create_prompt(resume_text, job_description)
        
        try:
            message = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # The response from Claude is in message.content[0].text
            # We need to parse this text to extract the JSON
            response_text = message.content[0].text
            suggestions = self._parse_response(response_text)
            return suggestions

        except Exception as e:
            # Handle API errors gracefully
            print(f"Error calling Claude API: {e}")
            return []

    def _create_prompt(self, resume_text: str, job_description: str) -> str:
        return f"""
        Analyze the following resume and job description. Your task is to provide specific, actionable suggestions to tailor the resume to the job description.

        Return a JSON array of objects, where each object has two keys: "original" and "suggested".
        - "original": The exact phrase or sentence from the resume to be replaced.
        - "suggested": The improved phrase or sentence that is more aligned with the job description.

        Focus on incorporating keywords from the job description, quantifying achievements, and using stronger action verbs. Only return the JSON array, with no other text or explanation.

        Here is the resume:
        ---
        {resume_text}
        ---

        Here is the job description:
        ---
        {job_description}
        ---

        JSON output:
        """

    def _parse_response(self, response_text: str) -> List[Dict[str, str]]:
        try:
            # Claude might sometimes wrap the JSON in a code block or add extra text.
            # We'll try to find the JSON block.
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1
            if json_start != -1 and json_end != -1:
                json_str = response_text[json_start:json_end]
                return json.loads(json_str)
            else:
                return []
        except json.JSONDecodeError:
            return [] # Return empty list if JSON is invalid

    def generate_cover_letter(self, resume_text: str, job_description: str) -> str:
        # To be implemented
        return "Mock Claude cover letter"

    def predict_interview_questions(self, job_description: str) -> list[str]:
        # To be implemented
        return ["Mock Claude interview question"]
