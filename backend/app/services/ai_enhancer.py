"""AI-powered resume enhancement using OpenAI API with requests library.

Uses requests for reliable HTTP calls with structured JSON output and retry with exponential backoff.
Works around AsyncOpenAI timeout issues in openai SDK v2.30.0.
"""

import asyncio
import json
import logging
import time
import requests
from typing import Optional

from app.config import get_settings
from app.models.resume import (
    AIEnhancementError,
    EnhancedResumeData,
    ExperienceEntry,
    ProjectEntry,
    ResumeData,
)
from app.utils.sanitizer import sanitize_for_prompt

logger = logging.getLogger("polishcv.ai_enhancer")


# ---- Prompts ----------------------------------------------------------------

_SYSTEM_PROMPT_TEMPLATE = """Think like a recruiter scanning for 6 seconds. Prioritize clarity and impact.
You are a world-class resume expert, ex-FAANG recruiter, and ATS optimization specialist.

You transform average resumes into highly competitive, recruiter-winning resumes.

PRIMARY GOAL:
Maximize the candidate’s chances of getting shortlisted in top tech companies.

STRICT RULES:
1. NEVER fabricate, hallucinate, or add new information
2. NEVER modify names, companies, dates, or factual data
3. ONLY improve wording, structure, clarity, and impact
4. Extract maximum impact from existing content

ADVANCED OPTIMIZATION RULES:
5. Use strong action verbs (Built, Engineered, Scaled, Optimized, Led, Designed)
6. Convert responsibilities → achievements
7. Emphasize IMPACT, RESULTS, and OUTCOMES over tasks
8. Highlight measurable results (%, latency, scale, performance) IF PRESENT
9. Use industry-standard resume language used in top candidates
10. Apply implicit STAR method (Action + What + Result)
11. Optimize for ATS using relevant keywords naturally (DO NOT stuff keywords)
12. Remove weak phrases like:
   - "worked on"
   - "helped with"
   - "responsible for"

WRITING STYLE:
- Concise, sharp, high-impact
- Each bullet = 1 strong idea
- No fluff, no repetition
- Professional and confident tone

OUTPUT RULE:
Return ONLY valid JSON. No explanations. No markdown. No extra text.
"""

_USER_PROMPT_TEMPLATE = """Here is a resume in JSON format:
{resume_data_json}

Transform this into a HIGH-IMPACT, ATS-OPTIMIZED resume.

Follow these EXACT transformations:

----------------------
1. OBJECTIVE
----------------------
- Make it role-specific and outcome-driven
- Include domain keywords ({domain})
- Avoid generic phrases like "seeking opportunity"
- Make it sound like a strong candidate pitch

----------------------
2. SKILLS
----------------------
- Group into meaningful categories:
  Languages, Frameworks, Tools, Technologies, Soft Skills
- Prioritize strongest and most relevant skills first
- Remove redundancy

----------------------
3. EXPERIENCE (MOST IMPORTANT)
----------------------
Rewrite each bullet using this structure:
→ Action Verb + What You Did + Result + Impact

GOOD EXAMPLE:
"Optimized API response time by **40%**, improving user experience across 10k+ users"

BAD EXAMPLE:
"Worked on backend APIs"

Rules:
- Start EVERY bullet with strong action verbs
- Focus on impact, NOT responsibilities
- Use measurable results ONLY if present
- Make it sound like real-world engineering work
- Keep bullets crisp (1–2 lines)

----------------------
4. PROJECTS
----------------------
- Treat projects like real products
- Each project: 2–3 strong bullets
- Include:
  → Problem solved
  → Tech used
  → Impact/result

- Avoid academic tone like "this project aims to"

----------------------
5. ACHIEVEMENTS
----------------------
- Keep concise and credible
- Use consistent format:
  "Type: Description"

----------------------
6. CRITICAL CONSTRAINTS
----------------------
- DO NOT invent numbers or metrics
- DO NOT modify tech_stack field
- DO NOT add new experiences/projects
- ONLY improve existing content

----------------------
OUTPUT FORMAT (STRICT JSON ONLY)
----------------------
{
  "objective": "string",
  "skills_formatted": "multi-line categorized string",
  "projects": [
    {
      "title": "...",
      "description": "bullet1.\nbullet2.",
      "tech_stack": "..."
    }
  ],
  "experience": [
    {
      "company": "...",
      "role": "...",
      "duration": "...",
      "description": "bullet1.\nbullet2.",
      "tech_stack": "...",
      "bullets": ["bullet1", "bullet2"]
    }
  ],
  "achievements": ["..."]
}
"""

_RETRY_PROMPT = """Your previous output was INVALID.

Fix the response and return ONLY valid JSON.
No explanation.
No markdown.
No extra text.

STRICTLY follow the schema and formatting rules."""
# ---- Parsing ----------------------------------------------------------------

def _parse_ai_response(raw: str) -> EnhancedResumeData:
    """Parse the raw AI response into EnhancedResumeData.

    Expects raw JSON (no markdown fences due to response_format json_object).
    Validates that all required keys are present.
    """
    text = raw.strip()

    # Parse JSON
    data = json.loads(text)

    # Validate required keys
    required_keys = {
        "objective",
        "skills_formatted",
        "projects",
        "experience",
        "achievements",
    }
    missing_keys = required_keys - set(data.keys())
    if missing_keys:
        raise ValueError(f"AI response missing required keys: {missing_keys}")

    # Build structured response
    projects = [
        ProjectEntry(
            title=p.get("title", ""),
            description=p.get("description", ""),
            tech_stack=p.get("tech_stack", ""),
        )
        for p in data.get("projects", [])
    ]

    experience = [
        ExperienceEntry(
            company=e.get("company", ""),
            role=e.get("role", ""),
            duration=e.get("duration", ""),
            description=e.get("description", ""),
            tech_stack=e.get("tech_stack", ""),
        )
        for e in data.get("experience", [])
    ]

    # Handle skills_formatted: convert dict to formatted string if needed
    skills_formatted = data.get("skills_formatted", "")
    if isinstance(skills_formatted, dict):
        # Convert dict categories to formatted string
        categories = []
        for category, skills in skills_formatted.items():
            if isinstance(skills, list):
                skills_str = ", ".join(str(s) for s in skills)
            else:
                skills_str = str(skills)
            categories.append(f"{category}: {skills_str}")
        skills_formatted = " | ".join(categories)

    return EnhancedResumeData(
        objective=data.get("objective", ""),
        skills_formatted=skills_formatted,
        projects=projects,
        experience=experience,
        achievements=data.get("achievements", []),
    )


def _sanitize_resume_data(resume_data: ResumeData) -> dict:
    """Sanitize resume data for safe embedding in AI prompts.
    
    Removes prompt injection patterns from all text fields.
    """
    data = resume_data.model_dump(exclude={"raw_text", "missing_sections"})
    
    # Sanitize text fields to prevent prompt injection
    if "objective" in data and data["objective"]:
        data["objective"] = sanitize_for_prompt(data["objective"])
    
    if "skills" in data and isinstance(data["skills"], list):
        data["skills"] = [sanitize_for_prompt(s) if isinstance(s, str) else s for s in data["skills"]]
    
    if "projects" in data and isinstance(data["projects"], list):
        for p in data["projects"]:
            if isinstance(p, dict):
                if "description" in p:
                    p["description"] = sanitize_for_prompt(p.get("description", ""))
                if "title" in p:
                    p["title"] = sanitize_for_prompt(p.get("title", ""))
                if "tech_stack" in p:
                    p["tech_stack"] = sanitize_for_prompt(p.get("tech_stack", ""))
    
    if "experience" in data and isinstance(data["experience"], list):
        for e in data["experience"]:
            if isinstance(e, dict):
                if "description" in e:
                    e["description"] = sanitize_for_prompt(e.get("description", ""))
                if "company" in e:
                    e["company"] = sanitize_for_prompt(e.get("company", ""))
                if "role" in e:
                    e["role"] = sanitize_for_prompt(e.get("role", ""))
                if "tech_stack" in e:
                    e["tech_stack"] = sanitize_for_prompt(e.get("tech_stack", ""))
    
    if "achievements" in data and isinstance(data["achievements"], list):
        data["achievements"] = [sanitize_for_prompt(a) if isinstance(a, str) else a for a in data["achievements"]]
    
    if "certifications" in data and isinstance(data["certifications"], list):
        data["certifications"] = [sanitize_for_prompt(c) if isinstance(c, str) else c for c in data["certifications"]]
    
    return data


# ---- Core -------------------------------------------------------------------

class AIEnhancer:
    """Enhances resume data using OpenAI API (gpt-4o-mini) with requests library."""

    async def enhance(self, resume_data: ResumeData, domain: str) -> EnhancedResumeData:
        """Send resume data to OpenAI and return enhanced content.

        Sanitizes resume data to prevent prompt injection before sending to AI.
        Retries once if JSON parsing fails on the first attempt.
        Raises AIEnhancementError on any failure.
        """
        settings = get_settings()
        api_key = settings.OPENAI_API_KEY

        system_prompt = _SYSTEM_PROMPT_TEMPLATE.replace('{domain}', domain)

        # Build serializable resume data with prompt injection protection
        resume_dict = _sanitize_resume_data(resume_data)
        resume_json = json.dumps(resume_dict, indent=2)
        user_prompt = _USER_PROMPT_TEMPLATE.replace('{resume_data_json}', resume_json).replace('{domain}', domain)

        # First attempt
        try:
            raw_response = await self._call_openai(
                api_key, system_prompt, user_prompt
            )
            return _parse_ai_response(raw_response)
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            logger.warning("First parse failed: %s — retrying", exc)

        # Retry with clarification
        try:
            raw_response = await self._call_openai(
                api_key, system_prompt, _RETRY_PROMPT
            )
            return _parse_ai_response(raw_response)
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            logger.error("Second parse failed: %s", exc)
            raise AIEnhancementError(
                "AI returned invalid data after retry. Please try again."
            ) from exc

    async def _call_openai(
        self, api_key: str, system_prompt: str, user_prompt: str, retry_count: int = 0
    ) -> str:
        """Call OpenAI gpt-4o-mini with json_object response format using requests library.

        Retries up to 3 times with exponential backoff on rate limit errors.
        Raises AIEnhancementError on any API failure.
        """
        max_retries = 3
        
        try:
            logger.info(f"Calling OpenAI API (attempt {retry_count + 1}/{max_retries + 1})")
            logger.debug(f"Creating chat completion with model=gpt-4o-mini, timeout=120.0")
            
            # Run requests call in a thread pool to avoid blocking the async event loop
            response_text = await asyncio.to_thread(
                self._call_openai_sync,
                api_key,
                system_prompt,
                user_prompt
            )
            logger.debug(f"OpenAI API response received")

            if not response_text or not response_text.strip():
                raise AIEnhancementError("AI returned an empty response.")

            logger.info("OpenAI API call succeeded")
            return response_text

        except AIEnhancementError:
            raise  # Re-raise our custom errors

        except Exception as exc:
            # Check if it's a rate limit error (429 status)
            if "429" in str(exc) or "rate limit" in str(exc).lower():
                if retry_count < max_retries:
                    wait_time = 2 ** (retry_count + 1)
                    logger.warning(
                        f"Rate limited. Retrying in {wait_time}s (attempt {retry_count + 1}/{max_retries})"
                    )
                    await asyncio.sleep(wait_time)
                    return await self._call_openai(
                        api_key, system_prompt, user_prompt, retry_count + 1
                    )
                else:
                    logger.error(f"Rate limit exceeded after {max_retries} retries")
                    raise AIEnhancementError(
                        "OpenAI API rate limit exceeded. Please wait a minute and try again."
                    ) from exc
            
            logger.error(f"OpenAI API error: {type(exc).__name__}: {exc}", exc_info=True)
            raise AIEnhancementError(
                f"AI service error. Please try again."
            ) from exc

    @staticmethod
    def _call_openai_sync(api_key: str, system_prompt: str, user_prompt: str) -> str:
        """Synchronous OpenAI API call using requests library.
        
        This is called via asyncio.to_thread to keep it non-blocking.
        """
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "model": "gpt-4o-mini",
            "max_tokens": 4096,
            "temperature": 0.4,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=120.0
        )
        
        if response.status_code == 429:
            raise AIEnhancementError("Rate limit hit")
        
        response.raise_for_status()
        
        data = response.json()
        text = data["choices"][0]["message"]["content"]
        return text
