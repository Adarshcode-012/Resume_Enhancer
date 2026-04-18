"""README generation router — POST /api/readme/generate"""

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from typing import Any

from app.routers.auth import get_current_user
from app.services.readme_generator import generate_readme_content
from app.utils.usage import check_and_increment

router = APIRouter(prefix="/api/readme", tags=["readme"])


class ReadmeRequest(BaseModel):
    resume_data: dict[str, Any]
    enhanced_data: dict[str, Any] | None = None


def _parse_skills_formatted(skills_formatted: str, flat_skills: list) -> tuple[list, list, list]:
    """Parse skills_formatted string (e.g. 'Languages: Python, JS\nFrameworks: FastAPI')."""
    languages: list[str] = []
    frameworks: list[str] = []
    tools: list[str] = []

    if skills_formatted:
        for line in skills_formatted.strip().splitlines():
            line = line.strip()
            if not line or ':' not in line:
                continue
            category, _, items_str = line.partition(':')
            items = [i.strip() for i in items_str.split(',') if i.strip()]
            cat = category.strip().lower()
            if any(k in cat for k in ('language', 'lang')):
                languages.extend(items)
            elif any(k in cat for k in ('framework', 'library', 'lib', 'ai', 'ml')):
                frameworks.extend(items)
            elif any(k in cat for k in ('tool', 'cloud', 'database', 'db', 'devops', 'platform')):
                tools.extend(items)
            else:
                frameworks.extend(items)

    if not (languages or frameworks or tools) and flat_skills:
        # fallback: dump everything into tools
        if isinstance(flat_skills, list):
            tools = [str(s) for s in flat_skills]

    return languages, frameworks, tools


def _build_readme_data(body: ReadmeRequest) -> dict:
    rd = body.resume_data
    ed = body.enhanced_data or {}

    # Contact fields — ResumeData stores these under a `contact` sub-dict
    contact = rd.get('contact', {}) or {}
    name     = contact.get('full_name', '')
    email    = contact.get('email', '')
    linkedin = contact.get('linkedin', '')
    github   = contact.get('github', '')
    location = contact.get('location', '')

    # Skills — prefer enhanced skills_formatted, fall back to raw skills list
    skills_formatted = ed.get('skills_formatted') or rd.get('skills_formatted', '')
    flat_skills = rd.get('skills', []) or []
    languages, frameworks, tools = _parse_skills_formatted(skills_formatted, flat_skills)

    # Experience — enhanced takes priority for descriptions
    raw_exp = ed.get('experience') or rd.get('experience', []) or []
    experience = []
    for exp in raw_exp:
        desc = exp.get('description', '')
        bullets = [line.strip() for line in desc.splitlines() if line.strip()] if desc else []
        experience.append({
            'role':    exp.get('role', exp.get('job_title', '')),
            'company': exp.get('company', ''),
            'dates':   exp.get('duration', exp.get('dates', '')),
            'bullets': bullets[:3],
        })

    # Projects — enhanced takes priority
    raw_proj = ed.get('projects') or rd.get('projects', []) or []
    projects = []
    for proj in raw_proj:
        desc = proj.get('description', '')
        bullets = [line.strip() for line in desc.splitlines() if line.strip()] if desc else []
        tech_raw = proj.get('tech_stack', proj.get('tech', proj.get('technologies', '')))
        if isinstance(tech_raw, str):
            tech_list = [t.strip() for t in tech_raw.replace('|', ',').split(',') if t.strip()]
        else:
            tech_list = list(tech_raw) if tech_raw else []
        projects.append({
            'name':        proj.get('title', proj.get('name', '')),
            'description': bullets[0] if bullets else desc,
            'tech':        tech_list,
            'github':      proj.get('github', proj.get('github_url', '')),
            'demo':        proj.get('demo', proj.get('demo_url', '')),
        })

    # Education
    edu_list = rd.get('education', []) or []
    edu_str = ''
    if edu_list:
        e = edu_list[0]
        parts = [e.get('degree', ''), e.get('institution', '')]
        edu_str = ' — '.join(p for p in parts if p)

    # Certifications & extras
    certs = rd.get('certifications', []) or []
    extras = rd.get('extracurricular', []) or []

    # Title — derive from objective first line or domain
    objective = ed.get('objective') or rd.get('objective', '')
    domain    = rd.get('domain', 'Software Engineer')
    title     = domain  # keep it short for the typing SVG

    return {
        'name':            name,
        'title':           title,
        'location':        location,
        'email':           email,
        'linkedin':        linkedin,
        'github':          github,
        'about':           objective,
        'languages':       languages,
        'frameworks':      frameworks,
        'tools':           tools,
        'experience':      experience,
        'projects':        projects,
        'education':       edu_str,
        'certifications':  certs,
        'extracurricular': extras,
    }


@router.post("/generate", response_class=PlainTextResponse)
async def generate_readme(body: ReadmeRequest, user: dict = Depends(get_current_user)) -> str:
    await check_and_increment(user, "readme")
    data = _build_readme_data(body)
    content = generate_readme_content(data)
    return content
