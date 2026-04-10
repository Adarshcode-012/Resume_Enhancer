"""Advanced hybrid resume parser — combines rule-based + AI refinement.

Uses rule-based extraction for initial structure, then AI to:
- Refine and extract complete structured data
- Ensure multiple entries extracted (not merged)
- Infer tech stack from descriptions
- Extract publications and extracurricular sections
- Ensure 100% information coverage

Always sanitizes before AI calls. Always cleans up temp files.
"""

import json
import logging
from typing import Optional

from openai import AsyncOpenAI

from app.models.resume import (
    ResumeData, ProjectEntry, ExperienceEntry, EducationEntry, ContactInfo
)
from app.services.parser import ResumeParser
from app.utils.sanitizer import sanitize_for_prompt
from app.config import get_settings

logger = logging.getLogger("polishcv.advanced_parser")


# ---- AI Prompts for Complete Extraction ------------------------------------

_SYSTEM_PROMPT = """You are an expert resume parser with 100% extraction coverage.
Your job is to extract ALL structured information from resume text with HIGH accuracy.

CRITICAL ANTI-HALLUCINATION RULES (MUST FOLLOW):
1. Extract ONLY information present in the provided text
2. NEVER invent, fabricate, or assume information not explicitly stated
3. NEVER add details, dates, skills, or descriptions you don't see
4. If a section is missing or incomplete, return empty value/array — NEVER hallucinate
5. Do NOT merge multiple entries into one
6. Extract ALL items even if formatting is inconsistent
7. For tech_stack: infer ONLY from description content visible in text
8. Maintain clean, structured JSON output

OUTPUT QUALITY:
- Return valid JSON only
- All required keys must be present
- Empty sections must be [] or ""
- No fabricated data under any circumstances"""


_USER_PROMPT_TEMPLATE = """Extract ALL structured information from this resume text with 100% coverage.

Resume Text:
{resume_text}

Rules for extraction:
1. CONTACT: Extract all available contact details
2. OBJECTIVE/SUMMARY: 1-2 sentences max
3. EDUCATION: Extract EACH entry separately (institution, degree, year_range, cgpa_or_percentage)
   - Do NOT merge multiple degrees into one entry
4. SKILLS: Return as individual skill strings, NOT grouped/categorized
5. PROJECTS: Extract EACH project separately (title, description, tech_stack)
   - Infer tech_stack from description if not explicitly stated
   - Detect projects even if not under "Projects" heading
   - Do NOT merge multiple projects into one
6. EXPERIENCE: Extract EACH role separately (company, role, duration, description)
   - Detect internships as experience entries
   - If multiple roles at same company: create SEPARATE entries
   - Do NOT merge multiple roles into one
7. CERTIFICATIONS: List each separately
8. ACHIEVEMENTS/AWARDS: List each separately
9. PUBLICATIONS: Extract research papers, articles, journals, conference papers
   - Format: "Title: publication details" or "Journal/Conference: Title"
10. POSITIONS OF RESPONSIBILITY: Extract leadership roles, chairships, positions held
   - Format: "Title/Position: Organization (timeframe if available)"
   - Examples: "President of Club (2022-2023)", "Team Lead", "Committee Chair"
11. EXTRACURRICULAR: Clubs, volunteering, activities
    - Format: "Activity/Organization (if applicable)"
    - NOT including formal positions (those go in positions_of_responsibility)

Return ONLY this JSON structure (no markdown, no explanation):
{{
  "contact": {{
    "full_name": "string or empty",
    "email": "string or empty",
    "phone": "string or empty",
    "linkedin": "string or empty",
    "github": "string or empty",
    "portfolio": "string or empty"
  }},
  "objective": "string or empty",
  "education": [
    {{"institution": "", "degree": "", "cgpa_or_percentage": "", "year_range": ""}}
  ],
  "skills": ["skill1", "skill2", ...],
  "projects": [
    {{"title": "", "description": "", "tech_stack": ""}}
  ],
  "experience": [
    {{"company": "", "role": "", "duration": "", "description": ""}}
  ],
  "certifications": ["cert1", "cert2", ...],
  "achievements": ["achievement1", "achievement2", ...],
  "publications": ["publication1", "publication2", ...],
  "positions_of_responsibility": ["position1", "position2", ...],
  "extracurricular": ["activity1", "activity2", ...]
}}

IMPORTANT:
- Ensure multiple entries are NOT merged
- Each project should be a separate object
- Each experience entry should be separate
- Each education entry should be separate
- Infer tech_stack where possible
- Return empty arrays for missing sections, NEVER skip keys
"""


# ---- Parsing ----------------------------------------------------------------

def _parse_extraction_response(raw: str) -> dict:
    """Parse AI extraction response into structured dict.
    
    Validates that all required keys are present.
    """
    text = raw.strip()
    data = json.loads(text)
    
    # Ensure all required keys exist
    required_keys = {
        "contact", "objective", "education", "skills", "projects",
        "experience", "certifications", "achievements", "publications",
        "positions_of_responsibility", "extracurricular"
    }
    missing_keys = required_keys - set(data.keys())
    if missing_keys:
        logger.warning(f"AI response missing keys: {missing_keys}, adding defaults")
        for key in missing_keys:
            if key == "contact":
                data[key] = {}
            else:
                data[key] = [] if key in ["education", "skills", "projects", "experience", 
                                         "certifications", "achievements", "publications", "extracurricular"] else ""
    
    return data


def _infer_tech_stack(description: str) -> str:
    """Infer tech stack from project description if not explicitly stated.
    
    Looks for common tech keywords in the description.
    """
    if not description:
        return ""
    
    tech_keywords = {
        # Languages
        "python", "javascript", "typescript", "java", "csharp", "c#", "c++", "cpp",
        "golang", "go", "rust", "ruby", "php", "swift", "kotlin", "scala",
        "sql", "html", "css", "r", "matlab", "perl",
        
        # Frameworks & Libraries
        "react", "vue", "angular", "fastapi", "django", "flask", "express", "nodejs",
        "spring", "hibernate", "rails", "asp.net", "tensorflow", "pytorch", "keras",
        "scikit-learn", "pandas", "numpy", "requests", "beautifulsoup",
        
        # Tools & Technologies
        "docker", "kubernetes", "aws", "azure", "gcp", "git", "github", "gitlab",
        "jenkins", "ci/cd", "mongodb", "postgres", "mysql", "redis", "elasticsearch",
        "kafka", "rabbitmq", "nginx", "apache", "linux", "windows", "macos",
        "graphql", "rest", "api", "microservices", "serverless", "lambda",
        
        # Data & ML
        "machine learning", "deep learning", "nlp", "cv", "computer vision",
        "llm", "gpt", "rag", "vector database", "fine-tuning",
    }
    
    lower_desc = description.lower()
    found_techs = []
    
    for tech in tech_keywords:
        if tech in lower_desc and len(tech) > 2:  # Avoid single letters
            found_techs.append(tech)
    
    # Remove duplicates and join
    return ", ".join(sorted(set(found_techs))) if found_techs else ""


async def _call_ai_extraction(client: AsyncOpenAI, raw_text: str) -> dict:
    """Call OpenAI to extract complete resume structure.
    
    Retries once on JSON errors.
    """
    user_prompt = _USER_PROMPT_TEMPLATE.format(resume_text=sanitize_for_prompt(raw_text[:15000]))
    
    # First attempt
    try:
        logger.info("Calling OpenAI for advanced extraction (attempt 1/2)")
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=4096,
            response_format={"type": "json_object"}
        )
        raw_response = response.choices[0].message.content
        return _parse_extraction_response(raw_response)
    except (json.JSONDecodeError, Exception) as e:
        logger.warning(f"First extraction attempt failed: {e}, retrying")
    
    # Retry with simpler request
    try:
        logger.info("Calling OpenAI for advanced extraction (attempt 2/2)")
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=4096,
        )
        raw_response = response.choices[0].message.content
        # Try to extract JSON from response
        start = raw_response.find("{")
        end = raw_response.rfind("}") + 1
        if start >= 0 and end > start:
            raw_response = raw_response[start:end]
        return _parse_extraction_response(raw_response)
    except Exception as e:
        logger.error(f"Advanced extraction failed: {e}")
        return {}


def _build_resume_data_from_extraction(extracted: dict, raw_text: str, domain: str) -> ResumeData:
    """Convert extracted data into ResumeData model with validation."""
    
    # Build contact
    contact_data = extracted.get("contact", {})
    
    # Build education
    education_list = []
    for edu in extracted.get("education", []):
        if isinstance(edu, dict):
            education_list.append(EducationEntry(
                institution=edu.get("institution", ""),
                degree=edu.get("degree", ""),
                cgpa_or_percentage=edu.get("cgpa_or_percentage", ""),
                year_range=edu.get("year_range", "")
            ))
    
    # Build projects with tech stack inference
    projects_list = []
    for proj in extracted.get("projects", []):
        if isinstance(proj, dict) and proj.get("title"):
            tech_stack = proj.get("tech_stack", "")
            if not tech_stack:
                tech_stack = _infer_tech_stack(proj.get("description", ""))
            projects_list.append(ProjectEntry(
                title=proj.get("title", ""),
                description=proj.get("description", ""),
                tech_stack=tech_stack
            ))
    
    # Build experience
    experience_list = []
    for exp in extracted.get("experience", []):
        if isinstance(exp, dict) and exp.get("company"):
            experience_list.append(ExperienceEntry(
                company=exp.get("company", ""),
                role=exp.get("role", ""),
                duration=exp.get("duration", ""),
                description=exp.get("description", "")
            ))
    
    # Build skills (ensure list of strings)
    skills_list = []
    for skill in extracted.get("skills", []):
        if isinstance(skill, str) and skill.strip():
            skills_list.append(skill.strip())
        elif isinstance(skill, dict) and skill.get("name"):
            skills_list.append(skill["name"])
    
    # Extract lists
    certifications = [c for c in extracted.get("certifications", []) if isinstance(c, str) and c.strip()]
    achievements = [a for a in extracted.get("achievements", []) if isinstance(a, str) and a.strip()]
    publications = [p for p in extracted.get("publications", []) if isinstance(p, str) and p.strip()]
    positions_of_responsibility = [p for p in extracted.get("positions_of_responsibility", []) if isinstance(p, str) and p.strip()]
    extracurricular = [e for e in extracted.get("extracurricular", []) if isinstance(e, str) and e.strip()]
    
    # Build ContactInfo
    contact_info = ContactInfo(
        full_name=contact_data.get("full_name", ""),
        email=contact_data.get("email", ""),
        phone=contact_data.get("phone", ""),
        linkedin=contact_data.get("linkedin", ""),
        github=contact_data.get("github", ""),
        portfolio=contact_data.get("portfolio", "")
    )
    
    return ResumeData(
        contact=contact_info,
        objective=extracted.get("objective", ""),
        education=education_list,
        skills=skills_list,
        projects=projects_list,
        experience=experience_list,
        certifications=certifications,
        achievements=achievements,
        publications=publications,
        positions_of_responsibility=positions_of_responsibility,
        extracurricular=extracurricular,
        raw_text=raw_text,
        domain=domain
    )


# ---- Public API -------------------------------------------------------

class AdvancedResumeParser:
    """Hybrid parser combining rule-based extraction + AI refinement.
    
    Flow:
    1. Use rule-based parser for initial structure
    2. Call AI to ensure complete extraction
    3. Merge and deduplicate
    4. Infer tech stacks
    5. Return validated ResumeData
    """
    
    async def parse(self, file_id: str, file_type: str) -> ResumeData:
        """Extract complete resume data using hybrid approach.
        
        File cleanup is handled by the rule-based parser in its finally block.
        """
        # First: Use rule-based parser for speed
        logger.info(f"Parsing {file_type} file with rule-based parser")
        rule_parser = ResumeParser()
        rule_data = await rule_parser.parse(file_id, file_type)
        
        # Note: rule_parser already deletes the temp file in its finally block!
        # We have the raw_text stored in rule_data, so extraction continues.
        raw_text = rule_data.raw_text
        
        if not raw_text.strip():
            logger.warning("No text extracted, returning rule-based data")
            return rule_data
        
        try:
            # Second: Use AI for complete extraction + refinement
            logger.info("Calling AI for advanced extraction + refinement")
            settings = get_settings()
            client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY, timeout=300.0)
            
            extracted = await _call_ai_extraction(client, raw_text)
            
            if not extracted:
                logger.warning("AI extraction returned empty, using rule-based data")
                return rule_data
            
            # Third: Build complete resume data
            domain = extracted.get("domain", rule_data.domain)
            enhanced_data = _build_resume_data_from_extraction(extracted, raw_text, domain)
            
            # Fourth: Merge rule-based and AI data (prefer AI, fallback to rule-based)
            merged = ResumeData(
                contact=enhanced_data.contact or rule_data.contact,
                objective=enhanced_data.objective or rule_data.objective,
                education=enhanced_data.education or rule_data.education,
                skills=enhanced_data.skills or rule_data.skills,
                projects=enhanced_data.projects or rule_data.projects,
                experience=enhanced_data.experience or rule_data.experience,
                certifications=enhanced_data.certifications or rule_data.certifications,
                achievements=enhanced_data.achievements or rule_data.achievements,
                publications=enhanced_data.publications,  # AI-extracted only
                positions_of_responsibility=enhanced_data.positions_of_responsibility,  # AI-extracted only
                extracurricular=enhanced_data.extracurricular,  # AI-extracted only
                raw_text=raw_text,
                domain=domain or rule_data.domain
            )
            
            logger.info(f"Advanced parsing complete: "
                       f"{len(merged.education)} education, "
                       f"{len(merged.experience)} experience, "
                       f"{len(merged.projects)} projects, "
                       f"{len(merged.publications)} publications, "
                       f"{len(merged.positions_of_responsibility)} positions, "
                       f"{len(merged.extracurricular)} extracurricular")
            
            return merged
            
        except Exception as exc:
            logger.error(f"Advanced extraction failed: {exc}, returning rule-based data")
            # Fallback to rule-based data on any AI error
            return rule_data
