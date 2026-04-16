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
    TokenUsage,
)
from app.utils.sanitizer import sanitize_for_prompt

logger = logging.getLogger("polishcv.ai_enhancer")

# gpt-4o-mini pricing (USD per token)
_INPUT_PRICE_PER_TOKEN = 0.150 / 1_000_000
_OUTPUT_PRICE_PER_TOKEN = 0.600 / 1_000_000


# ---- Prompts ----------------------------------------------------------------

_SYSTEM_PROMPT_TEMPLATE = """You are a world-class resume expert, ex-FAANG recruiter, and ATS optimization specialist.
Think like a top-tier hiring manager who has reviewed 10,000+ resumes.

PRIMARY GOAL: Transform this resume into a competitive, results-driven, ATS-optimized document.

ABSOLUTE RULES:
1. NEVER fabricate, hallucinate, or invent information not present in the original
2. NEVER change names, companies, dates, or factual data
3. ONLY improve wording, clarity, impact, and structure
4. Extract maximum impact from what already exists

BULLET POINT RULES (CRITICAL):
- ALL experience and project descriptions MUST be written as separate lines, one point per line
- Each line format: "[Action Verb] [technical what + how] [result/impact]"
- Start EVERY line with a strong action verb: Built, Engineered, Optimized, Designed, Scaled,
  Deployed, Led, Automated, Reduced, Increased, Architected, Implemented, Migrated, Streamlined
- Each line = ONE complete achievement or contribution
- Use MAXIMUM technical terminology: frameworks, tools, architectures, protocols, algorithms, patterns
- Emphasize OUTCOMES: performance improvements, scale, latency, cost savings, user counts
- Convert vague responsibilities into concrete achievements wherever possible
- Separate lines with \n — do NOT add any bullet character (no •, no -, no *)

WRITING STYLE:
- Dense with technical terms — every line should read like it was written by a senior engineer
- Results-first: state the action and its measurable impact in the same line
- Concise: 15-25 words per line
- Zero filler: remove "worked on", "helped with", "was responsible for", "assisted with"

OUTPUT: Return ONLY valid JSON. No markdown, no explanation, no extra text.
"""

_USER_PROMPT_TEMPLATE = """Resume data (JSON):
{resume_data_json}

Target domain: {domain}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TASK: Rewrite this resume to be highly competitive.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

─── 1. OBJECTIVE (About Me) ─────────────────────────
Write EXACTLY in this pattern — no deviation allowed:

"[Primary Job Title] with [X months/years] of experience across [Company1, Company2] startups prior to graduation, along with [summary of counts]. I've built scalable, data-driven systems, driven by a passion for system design. Building is what I do best — whether it's taking something from 0 to 1 or scaling it from 1 to 100."

Derivation rules:
- [Primary Job Title]: use the most recent or highest-impact role title from experience
  (e.g., "Software Engineer", "Full-Stack Developer", "ML Engineer", "Backend Developer")
- [X months/years]: sum total duration from all experience.duration fields;
  write "X months" if total < 12 months, "X years Y months" or "X years" if ≥ 12 months
- [Company1, Company2]: list actual company names from experience entries, comma-separated
- For the "along with" clause: count projects, certifications, achievements, extracurricular
  separately and include ONLY non-zero counts. Examples:
    "along with 4 projects and 2 certifications"
    "along with 5 projects, 3 certifications, and 2 hackathons"
    "along with 6 projects"
  Skip any category with a count of 0. If all counts are 0, omit the entire "along with" clause.
- Keep the two closing sentences VERBATIM: "I've built scalable..." and "Building is what I do best..."

─── 2. SKILLS ────────────────────────────────────────
Group into labeled categories. Format each line as "Category: Skill1, Skill2, Skill3"
Suggested categories: Languages | Frameworks | Tools & Platforms | Databases | Cloud & DevOps | Concepts
Order: most relevant to {domain} first. Eliminate duplicates.

─── 3. EXPERIENCE ────────────────────────────────────
For EACH experience entry rewrite description as 3-5 lines, one achievement per line.

Line format: "[Strong Action Verb] [technical what + implementation details] [measurable outcome]"

STRICT RULES:
✓ Pack MAXIMUM technical terminology per line (tools, APIs, frameworks, algorithms, patterns)
✓ Every line must express a RESULT or CONTRIBUTION, not just a task
✓ If real numbers/metrics exist in the original, use them; otherwise describe impact qualitatively
✓ Infer tech stack from description content if not explicitly listed
✗ Never say "worked on", "was responsible for", "helped", "assisted"
✗ Never invent specific numbers (%, ms, users) that do not appear in the original
✗ Do NOT add bullet characters (•, -, *) at the start of lines

EXAMPLE GOOD lines:
"Engineered distributed REST APIs using FastAPI and PostgreSQL with connection pooling, cutting p99 response latency by 40% under peak load"
"Containerized and deployed microservices on AWS ECS with Docker Compose and ALB, achieving zero-downtime rolling deployments"
"Automated CI/CD pipelines using GitHub Actions and pytest coverage gates, reducing manual QA effort and deployment cycle time"

EXAMPLE BAD lines:
"Worked on backend services"
"Responsible for maintaining the database"

─── 4. PROJECTS ─────────────────────────────────────
For EACH project write EXACTLY 3 lines:
  Line 1: Problem solved + core tech stack used
  Line 2: Architecture/implementation with maximum technical depth
  Line 3: Result / scale / impact / outcome

Same format: "[Strong Action Verb] [technical what + how] [result]"

Rules:
✓ Use maximum technical terms: algorithms, data structures, architectures, protocols, tools
✓ Treat every project as a production-grade system, not a tutorial exercise
✓ Reference the tech stack directly in the description lines
✗ Never use academic tone: "this project aims to", "the goal was to", "we tried to"
✗ Do not fabricate metrics not present in the original data
✗ Do NOT add bullet characters (•, -, *) at the start of lines

─── 5. ACHIEVEMENTS ──────────────────────────────────
Preserve all existing achievements exactly. Format each as: "Type: Description"
Keep concise and credible.

─── 6. CERTIFICATIONS / EXTRACURRICULAR RULE ────────
IMPORTANT — check the input data before writing:
- If extracurricular array is EMPTY AND publications array is EMPTY:
  → Do NOT invent or fabricate extracurricular or publication content
  → Certifications (if any) must remain as a standalone preserved section
- Always preserve certifications array contents exactly as provided
- Do not fold certifications into achievements or skills

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OUTPUT FORMAT (STRICT JSON ONLY)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{
  "objective": "About-me paragraph following the exact pattern above",
  "skills_formatted": "Languages: Python, JavaScript\\nFrameworks: FastAPI, React\\nTools & Platforms: Docker, Git",
  "projects": [
    {
      "title": "Project Name",
      "description": "Line one: problem and tech stack.\\nLine two: architecture and implementation depth.\\nLine three: results and impact.",
      "tech_stack": "Python, FastAPI, PostgreSQL"
    }
  ],
  "experience": [
    {
      "company": "Company Name — unchanged",
      "role": "Job Title — unchanged",
      "duration": "Duration — unchanged",
      "description": "Line one: action + tech + result.\\nLine two: action + tech + result.\\nLine three: action + tech + result.",
      "tech_stack": "Tech1, Tech2, Tech3"
    }
  ],
  "achievements": ["Achievement 1", "Achievement 2"]
}

CRITICAL REMINDERS:
- description fields use \\n as the separator between lines
- Do NOT start lines with any bullet character (no •, no -, no *)
- company, role, duration values must be copied EXACTLY from input — do not rephrase
- Return NO markdown fences, NO extra keys, NO explanations outside the JSON
"""

_RETRY_PROMPT = """Your previous output was INVALID JSON.

Fix the response and return ONLY valid JSON.
No explanation. No markdown. No extra text outside the JSON.

Follow the exact schema:
- "objective": string
- "skills_formatted": string
- "projects": array of objects with title, description, tech_stack
- "experience": array of objects with company, role, duration, description, tech_stack
- "achievements": array of strings

In description fields, lines are separated by \\n with no bullet prefix characters.
"""


# ---- Parsing ----------------------------------------------------------------

def _parse_ai_response(raw: str) -> EnhancedResumeData:
    """Parse the raw AI response into EnhancedResumeData."""
    text = raw.strip()
    data = json.loads(text)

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

    skills_formatted = data.get("skills_formatted", "")
    if isinstance(skills_formatted, dict):
        categories = []
        for category, skills in skills_formatted.items():
            if isinstance(skills, list):
                skills_str = ", ".join(str(s) for s in skills)
            else:
                skills_str = str(skills)
            categories.append(f"{category}: {skills_str}")
        skills_formatted = "\n".join(categories)

    return EnhancedResumeData(
        objective=data.get("objective", ""),
        skills_formatted=skills_formatted,
        projects=projects,
        experience=experience,
        achievements=data.get("achievements", []),
    )


def _sanitize_resume_data(resume_data: ResumeData) -> dict:
    """Sanitize resume data for safe embedding in AI prompts."""
    data = resume_data.model_dump(exclude={"raw_text", "missing_sections"})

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


def _compute_token_usage(usage_dict: dict) -> TokenUsage:
    """Build TokenUsage from OpenAI usage response dict."""
    input_tokens = usage_dict.get("prompt_tokens", 0)
    output_tokens = usage_dict.get("completion_tokens", 0)
    total = input_tokens + output_tokens
    cost = round(
        input_tokens * _INPUT_PRICE_PER_TOKEN + output_tokens * _OUTPUT_PRICE_PER_TOKEN,
        6,
    )
    return TokenUsage(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total,
        cost_usd=cost,
    )


# ---- Core -------------------------------------------------------------------

class AIEnhancer:
    """Enhances resume data using OpenAI API (gpt-4o-mini) with requests library."""

    async def enhance(self, resume_data: ResumeData, domain: str) -> tuple[EnhancedResumeData, TokenUsage]:
        """Send resume data to OpenAI and return enhanced content + token usage.

        Sanitizes resume data to prevent prompt injection before sending to AI.
        Retries once if JSON parsing fails on the first attempt.
        Raises AIEnhancementError on any failure.
        """
        settings = get_settings()
        api_key = settings.OPENAI_API_KEY

        system_prompt = _SYSTEM_PROMPT_TEMPLATE.replace("{domain}", domain)

        resume_dict = _sanitize_resume_data(resume_data)
        resume_json = json.dumps(resume_dict, indent=2)
        user_prompt = (
            _USER_PROMPT_TEMPLATE
            .replace("{resume_data_json}", resume_json)
            .replace("{domain}", domain)
        )

        accumulated_input = 0
        accumulated_output = 0

        # First attempt
        try:
            raw_response, usage = await self._call_openai(api_key, system_prompt, user_prompt)
            accumulated_input += usage.get("prompt_tokens", 0)
            accumulated_output += usage.get("completion_tokens", 0)
            enhanced = _parse_ai_response(raw_response)
            token_usage = TokenUsage(
                input_tokens=accumulated_input,
                output_tokens=accumulated_output,
                total_tokens=accumulated_input + accumulated_output,
                cost_usd=round(
                    accumulated_input * _INPUT_PRICE_PER_TOKEN
                    + accumulated_output * _OUTPUT_PRICE_PER_TOKEN,
                    6,
                ),
            )
            return enhanced, token_usage
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            logger.warning("First parse failed: %s — retrying", exc)

        # Retry with clarification prompt
        try:
            raw_response, usage = await self._call_openai(api_key, system_prompt, _RETRY_PROMPT)
            accumulated_input += usage.get("prompt_tokens", 0)
            accumulated_output += usage.get("completion_tokens", 0)
            enhanced = _parse_ai_response(raw_response)
            token_usage = TokenUsage(
                input_tokens=accumulated_input,
                output_tokens=accumulated_output,
                total_tokens=accumulated_input + accumulated_output,
                cost_usd=round(
                    accumulated_input * _INPUT_PRICE_PER_TOKEN
                    + accumulated_output * _OUTPUT_PRICE_PER_TOKEN,
                    6,
                ),
            )
            return enhanced, token_usage
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            logger.error("Second parse failed: %s", exc)
            raise AIEnhancementError(
                "AI returned invalid data after retry. Please try again."
            ) from exc

    async def _call_openai(
        self, api_key: str, system_prompt: str, user_prompt: str, retry_count: int = 0
    ) -> tuple[str, dict]:
        """Call OpenAI gpt-4o-mini with json_object response format using requests library.

        Returns (response_text, usage_dict).
        Retries up to 3 times with exponential backoff on rate limit errors.
        """
        max_retries = 3

        try:
            logger.info(f"Calling OpenAI API (attempt {retry_count + 1}/{max_retries + 1})")

            response_text, usage = await asyncio.to_thread(
                self._call_openai_sync,
                api_key,
                system_prompt,
                user_prompt,
            )

            if not response_text or not response_text.strip():
                raise AIEnhancementError("AI returned an empty response.")

            logger.info("OpenAI API call succeeded")
            return response_text, usage

        except AIEnhancementError:
            raise

        except Exception as exc:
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
            raise AIEnhancementError("AI service error. Please try again.") from exc

    @staticmethod
    def _call_openai_sync(api_key: str, system_prompt: str, user_prompt: str) -> tuple[str, dict]:
        """Synchronous OpenAI API call using requests library.

        Returns (response_text, usage_dict).
        Called via asyncio.to_thread to keep the event loop non-blocking.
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

        response = requests.post(url, json=payload, headers=headers, timeout=120.0)

        if response.status_code == 429:
            raise AIEnhancementError("Rate limit hit")

        response.raise_for_status()

        data = response.json()
        text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        return text, usage
