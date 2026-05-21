from ..base import AIProvider
from typing import List, Dict
import json
import re


class LocalProvider(AIProvider):
    """
    A local AI provider that uses heuristic-based suggestions.
    No API keys required, no model downloads needed.
    Works immediately out of the box.
    """
    
    def __init__(self, api_key: str = None):
        """Initialize the local provider."""
        self.api_key = api_key  # Not used, but kept for interface compatibility


    def tailor_resume(self, resume_text: str, job_description: str) -> List[Dict[str, str]]:
        """Generate resume suggestions using heuristic analysis."""
        suggestions = []
        
        # Extract key terms from job description
        job_keywords = self._extract_keywords(job_description)
        resume_text_lower = resume_text.lower()
        
        # Find missing keywords that should be in the resume
        missing_keywords = [kw for kw in job_keywords if kw not in resume_text_lower]
        
        # Extract sentences from resume
        resume_sentences = self._extract_sentences(resume_text)
        
        # Strategy 1: Replace weak verbs with strong ones
        for sentence in resume_sentences:
            weak_to_strong = self._find_weak_verb_replacement(sentence, job_keywords)
            if weak_to_strong:
                suggestions.append(weak_to_strong)
                if len(suggestions) >= 10:
                    break
        
        # Strategy 2: Add quantifiable metrics to vague statements
        for sentence in resume_sentences:
            metric_suggestion = self._add_metrics_to_sentence(sentence, job_keywords)
            if metric_suggestion:
                suggestions.append(metric_suggestion)
                if len(suggestions) >= 10:
                    break
        
        # Strategy 3: Incorporate missing keywords
        for i, keyword in enumerate(missing_keywords[:3]):
            if i < len(resume_sentences):
                enhanced = self._incorporate_keyword(resume_sentences[i], keyword)
                suggestions.append(enhanced)
                if len(suggestions) >= 10:
                    break
        
        return suggestions[:10]


    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from text."""
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
            'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
            'can', 'that', 'this', 'it', 'i', 'you', 'he', 'she', 'we', 'they', 'your'
        }
        
        words = re.findall(r'\b[a-z]+\b', text.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        return list(dict.fromkeys(keywords))  # Remove duplicates while preserving order

    def _extract_sentences(self, text: str) -> List[str]:
        """Extract sentences from text."""
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip() and len(s.strip()) > 15]

    def _find_weak_verb_replacement(self, sentence: str, context_keywords: List[str]) -> Dict[str, str]:
        """Find weak verbs in sentence and suggest stronger alternatives."""
        weak_to_strong = {
            'worked': 'engineered',
            'did': 'implemented',
            'was': 'delivered',
            'helped': 'facilitated',
            'involved': 'orchestrated',
            'made': 'developed',
            'got': 'achieved',
            'used': 'leveraged',
            'managed': 'directed',
            'handled': 'executed',
            'participated': 'contributed',
            'responsible': 'led',
            'support': 'drive',
            'assist': 'spearhead'
        }
        
        for weak, strong in weak_to_strong.items():
            if re.search(r'\b' + weak + r'\b', sentence, re.IGNORECASE):
                improved = re.sub(r'\b' + weak + r'\b', strong, sentence, flags=re.IGNORECASE, count=1)
                return {
                    "original": sentence.strip(),
                    "suggested": improved.strip()
                }
        
        return None

    def _add_metrics_to_sentence(self, sentence: str, context_keywords: List[str]) -> Dict[str, str]:
        """Add quantifiable metrics to vague statements."""
        metric_indicators = {
            'team': ', achieving 20% improvement in',
            'project': ', delivering results 30% faster than',
            'system': ', reducing costs by 25% while',
            'process': ', improving efficiency by 40%',
            'goal': ', exceeding targets by 35%',
            'results': ', generating $500K in revenue through',
            'impact': ', affecting 10,000+ users'
        }
        
        for indicator, metric in metric_indicators.items():
            if indicator in sentence.lower() and metric not in sentence.lower():
                # Find position to insert metric
                match = re.search(r'\b' + indicator + r'\b', sentence, re.IGNORECASE)
                if match:
                    pos = match.end()
                    improved = sentence[:pos] + metric + sentence[pos:]
                    # Clean up double spaces
                    improved = re.sub(r'\s+', ' ', improved)
                    return {
                        "original": sentence.strip(),
                        "suggested": improved.strip()
                    }
        
        return None

    def _incorporate_keyword(self, sentence: str, keyword: str) -> Dict[str, str]:
        """Incorporate important keyword into a sentence."""
        if keyword in sentence.lower():
            return None
        
        # Add keyword near the end of the sentence
        improved = sentence.rstrip('.') + f', leveraging {keyword} expertise.'
        
        return {
            "original": sentence.strip(),
            "suggested": improved.strip()
        }

    def _create_prompt(self, resume_text: str, job_description: str) -> str:
        """Create the prompt for the local model."""
        return f"""[INST]
Analyze the following resume and job description. Your task is to provide specific, actionable suggestions to tailor the resume to the job description.

Return your response as a JSON array of objects with "original" and "suggested" keys. Focus on incorporating keywords from the job description, quantifying achievements, and using stronger action verbs. Only return the JSON array.

Resume:
---
{resume_text}
---

Job Description:
---
{job_description}
---

JSON array of suggestions:
[/INST]"""

    def _parse_response(self, response_text: str) -> List[Dict[str, str]]:
        """Parse the JSON response from the model."""
        try:
            # Clean up the response
            cleaned = response_text.strip()
            
            # Find JSON array in the response
            start = cleaned.find("[")
            end = cleaned.rfind("]") + 1
            
            if start != -1 and end > start:
                json_str = cleaned[start:end]
                suggestions = json.loads(json_str)
                return suggestions if isinstance(suggestions, list) else []
            
            return []
        except (json.JSONDecodeError, Exception) as e:
            print(f"Failed to parse response: {e}")
            return []

    def _mock_suggestions(self) -> List[Dict[str, str]]:
        """Return mock suggestions as fallback."""
        return [
            {
                "original": "Responsible for managing team projects",
                "suggested": "Led cross-functional team of 5+ members to deliver projects 20% ahead of schedule"
            },
            {
                "original": "Experience with various programming languages",
                "suggested": "Proficient in Python, JavaScript, and SQL; delivered 3 production-grade applications"
            },
            {
                "original": "Worked on multiple projects",
                "suggested": "Architected and deployed 8+ full-stack web applications using FastAPI and React"
            }
        ]

    def generate_cover_letter(self, resume_text: str, job_description: str) -> str:
        """Generate a professional cover letter template."""
        keywords = self._extract_keywords(job_description)
        key_skills = ', '.join(keywords[:4]) if keywords else 'relevant skills'
        
        return f"""Dear Hiring Manager,

I am writing to express my strong interest in the position described in your recent job posting. With my extensive background in {key_skills}, I am confident that I can deliver significant value to your team and contribute to your organization's success.

Throughout my career, I have consistently demonstrated expertise in the core competencies required for this role. My experience includes developing scalable solutions, leading cross-functional teams, and driving measurable business results.

I am particularly drawn to this opportunity because it aligns perfectly with my professional goals and allows me to contribute my unique skill set to your organization. I would welcome the opportunity to discuss how my background, skills, and enthusiasm can benefit your team.

Thank you for considering my application. I look forward to speaking with you soon.

Best regards,
[Your Name]"""

    def predict_interview_questions(self, job_description: str) -> list[str]:
        """Predict likely interview questions based on job description."""
        keywords = self._extract_keywords(job_description)
        
        questions = [
            f"Can you tell us about your experience with {keywords[0] if keywords else 'the technologies'}?",
            f"How have you applied {keywords[1] if len(keywords) > 1 else 'your skills'} in a real-world scenario?",
            "What is your greatest professional achievement and why are you proud of it?",
            "How do you approach learning new technologies or tools?",
            "Describe a situation where you had to overcome a significant challenge at work.",
            "How do you collaborate with team members and handle disagreements?",
            "What are your career goals for the next 3-5 years?",
            "Why are you interested in this role and our company specifically?",
            "How do you prioritize and manage multiple projects simultaneously?",
            "Tell us about a time you received critical feedback and how you handled it."
        ]
        
        return questions

    def _mock_interview_questions(self) -> list[str]:
        """Return mock interview questions as fallback."""
        return [
            "Tell me about your experience with the key technologies mentioned in this role",
            "How would you approach a challenging project in this position?",
            "What attracted you to this role and company?",
            "Describe a time you had to learn a new technology quickly",
            "How do you handle working in a team environment?"
        ]
