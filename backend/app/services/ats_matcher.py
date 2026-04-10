"""ATS (Applicant Tracking System) keyword matcher."""

import logging
import re
from collections import Counter

from app.models.ats import ATSResult, KeywordResult
from app.models.resume import EnhancedResumeData

logger = logging.getLogger("polishcv.ats_matcher")

# Common filler words to exclude from keyword extraction
STOP_WORDS: set[str] = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "must",
    "it", "its", "this", "that", "these", "those", "i", "you", "we", "they",
    "he", "she", "my", "your", "our", "their", "his", "her", "not", "no",
    "so", "if", "as", "up", "about", "into", "over", "after", "what",
    "all", "each", "every", "both", "few", "more", "most", "other", "some",
    "such", "than", "very", "just", "also", "how", "who", "which", "when",
    "where", "why", "able", "etc", "per", "via", "including", "such",
}

# Common 2-word phrases (technical terms, methodologies)
COMMON_PHRASES: set[str] = {
    "machine learning", "deep learning", "data science", "rest api", "web api",
    "cloud computing", "agile scrum", "ci/cd", "devops", "software engineer",
    "full stack", "front end", "back end", "user experience", "user interface",
    "natural language", "computer vision", "supervised learning", "unsupervised learning",
    "neural network", "object oriented", "functional programming", "async/await",
    "database design", "system design", "api design", "mobile development",
}


def _extract_keywords(text: str) -> list[str]:
    """Extract meaningful keywords and phrases from text.
    
    Returns single words and common 2-word phrases, excluding stop words.
    """
    text_lower = text.lower()
    
    # Extract 2-word phrases first
    phrases: list[str] = []
    for phrase in COMMON_PHRASES:
        if phrase in text_lower:
            phrases.append(phrase)
    
    # Extract single words
    words = re.findall(r"\b[a-zA-Z][a-zA-Z+#./-]*\b", text_lower)
    single_words = [
        w for w in set(words)
        if w not in STOP_WORDS and len(w) >= 2
    ]
    
    # Combine and deduplicate
    all_keywords = list(set(phrases + single_words))
    # Sort by frequency in original text
    counts = Counter(w for w in (phrases + single_words))
    return sorted(all_keywords, key=lambda x: counts[x], reverse=True)


def _find_section(text: str, keyword: str) -> str:
    """Determine which section of the resume contains the keyword.
    
    Returns section name or empty string if not found.
    """
    if not text:
        return ""
    
    text_lower = text.lower()
    if keyword not in text_lower:
        return ""
    
    # Simple heuristic: check if keyword is in any major section
    sections = {
        "Skills": ["skill", "competenc", "technolog"],
        "Experience": ["compan", "role", "employ", "work", "position"],
        "Projects": ["project", "academic", "personal"],
        "Education": ["univers", "college", "school", "degree", "graduat"],
        "Achievements": ["award", "achievement", "honor"],
    }
    
    # Find context around keyword
    idx = text_lower.find(keyword)
    if idx == -1:
        return ""
    
    # Look backward for section marker
    context_start = max(0, idx - 500)
    context = text_lower[context_start:idx]
    
    for section, markers in sections.items():
        if any(marker in context for marker in markers):
            return section
    
    return "Resume"


class ATSMatcher:
    """Matches resume content against job description keywords."""

    async def match(
        self, enhanced_resume: EnhancedResumeData, job_description: str
    ) -> ATSResult:
        """Compare enhanced resume against JD keywords.
        
        Returns ATS score (0-100), keyword matches, and suggestions.
        """
        # Handle empty JD
        if not job_description or not job_description.strip():
            return ATSResult(
                score=None,
                total_keywords=0,
                found_count=0,
                missing_count=0,
                keywords=[],
                suggestions=["Provide a job description to analyze."],
            )
        
        # Build combined resume text from all fields
        resume_text = self._build_resume_text(enhanced_resume)
        resume_lower = resume_text.lower()
        
        # Extract JD keywords
        jd_keywords = _extract_keywords(job_description)
        if not jd_keywords:
            return ATSResult(
                score=0,
                total_keywords=0,
                found_count=0,
                missing_count=0,
                keywords=[],
                suggestions=["The job description appears empty."],
            )
        
        # Match keywords
        keyword_results: list[KeywordResult] = []
        found_count = 0
        
        for keyword in jd_keywords:
            if keyword in resume_lower:
                section = _find_section(resume_text, keyword)
                keyword_results.append(KeywordResult(
                    keyword=keyword,
                    status="found",
                    found_in_section=section,
                ))
                found_count += 1
            else:
                keyword_results.append(KeywordResult(
                    keyword=keyword,
                    status="missing",
                ))
        
        # Calculate score
        total_keywords = len(jd_keywords)
        missing_count = total_keywords - found_count
        score = int((found_count / total_keywords) * 100) if total_keywords > 0 else 0
        score = max(0, min(100, score))  # Clamp 0-100
        
        # Generate suggestions
        suggestions = self._generate_suggestions(
            score, missing_count, keyword_results, enhanced_resume
        )
        
        return ATSResult(
            score=score,
            total_keywords=total_keywords,
            found_count=found_count,
            missing_count=missing_count,
            keywords=keyword_results,
            suggestions=suggestions,
        )

    def _build_resume_text(self, resume: EnhancedResumeData) -> str:
        """Build combined text from all resume fields."""
        parts: list[str] = [
            resume.objective,
            " ".join(resume.achievements),
            resume.skills_formatted,
        ]
        
        for project in resume.projects:
            parts.extend([project.title, project.description, project.tech_stack])
        
        for exp in resume.experience:
            parts.extend([exp.company, exp.role, exp.duration, exp.description])
        
        return " ".join(p for p in parts if p)

    def _generate_suggestions(
        self,
        score: int,
        missing_count: int,
        keyword_results: list[KeywordResult],
        resume: EnhancedResumeData,
    ) -> list[str]:
        """Generate actionable suggestions based on match results."""
        suggestions: list[str] = []
        
        # Top missing keywords
        missing_kws = [kr.keyword for kr in keyword_results if kr.status == "missing"]
        if missing_kws and len(missing_kws) <= 5:
            suggestions.append(
                f"Consider adding these keywords to your resume: {', '.join(missing_kws[:5])}"
            )
        elif missing_kws:
            suggestions.append(
                f"Consider adding these keywords: {', '.join(missing_kws[:5])}"
            )
        
        # Score-based suggestions
        if score < 50:
            suggestions.append(
                "Your resume matches less than 50% of the JD keywords. "
                "Consider tailoring it more specifically to this role."
            )
        elif score >= 80:
            suggestions.append(
                "Excellent keyword match! Focus on adding quantifiable achievements."
            )
        
        # Check if skills are missing
        skills_count = len(resume.skills_formatted)
        if skills_count < 5:
            suggestions.append(
                "Consider expanding your skills section with more technical keywords."
            )
        
        if not suggestions:
            suggestions.append("Your resume aligns well with this job description.")
        
        return suggestions

