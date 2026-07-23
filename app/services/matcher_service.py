# app/services/matcher_service.py
import re
from typing import Set, Dict, Any

class MatcherService:
    @staticmethod
    def _clean_and_tokenize(text: str) -> Set[str]:
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        tokens = {word for word in text.split() if len(word) > 2}
        return tokens

    @classmethod
    def calculate_match(cls, cv_text: str, job_description: str) -> Dict[str, Any]:
        cv_tokens = cls._clean_and_tokenize(cv_text)
        job_tokens = cls._clean_and_tokenize(job_description)
        
        if not job_tokens:
            return {"match_percentage": 0.0, "matched_keywords": []}
            
        matched_keywords = job_tokens.intersection(cv_tokens)
        match_percentage = (len(matched_keywords) / len(job_tokens)) * 100
        
        return {
            
            "match_percentage": round(match_percentage, 2),
            "matched_keywords": list(matched_keywords),
            "total_job_keywords": len(job_tokens),
            "total_matched_count": len(matched_keywords)
        }