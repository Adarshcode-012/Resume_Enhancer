"""Portfolio generation router — POST /api/portfolio/generate"""

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Any

from app.routers.auth import get_current_user
from app.services.portfolio_generator import fill_portfolio, THEMES
from app.utils.usage import check_and_increment

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


class PortfolioRequest(BaseModel):
    resume_data: dict[str, Any]
    enhanced_data: dict[str, Any] | None = None
    theme: str = 'blue'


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
        if isinstance(flat_skills, list):
            tools = [str(s) for s in flat_skills]

    return languages, frameworks, tools


def _build_portfolio_data(body: PortfolioRequest) -> dict:
    rd = body.resume_data
    ed = body.enhanced_data or {}

    # Contact fields
    contact  = rd.get('contact', {}) or {}
    name     = contact.get('full_name', '')
    email    = contact.get('email', '')
    phone    = contact.get('phone', '')
    linkedin = contact.get('linkedin', '')
    github   = contact.get('github', '')
    location = contact.get('location', '')

    initials = ''.join(w[0].upper() for w in name.split()[:2]) if name else 'XX'

    # Skills
    skills_formatted = ed.get('skills_formatted') or rd.get('skills_formatted', '')
    flat_skills = rd.get('skills', []) or []
    languages, frameworks, tools = _parse_skills_formatted(skills_formatted, flat_skills)

    # Experience — enhanced takes priority for descriptions
    raw_exp = ed.get('experience') or rd.get('experience', []) or []
    experience = []
    for exp in raw_exp:
        desc = exp.get('description', '')
        bullets = [line.strip() for line in desc.splitlines() if line.strip()] if desc else []
        tech_raw = exp.get('tech_stack', exp.get('tech', ''))
        if isinstance(tech_raw, str):
            tech_list = [t.strip() for t in tech_raw.replace('|', ',').split(',') if t.strip()]
        else:
            tech_list = list(tech_raw) if tech_raw else []
        experience.append({
            'role':     exp.get('role', exp.get('job_title', '')),
            'company':  exp.get('company', ''),
            'dates':    exp.get('duration', exp.get('dates', '')),
            'location': exp.get('location', ''),
            'tech':     tech_list,
            'bullets':  bullets[:4],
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
            'name':   proj.get('title', proj.get('name', '')),
            'tech':   tech_list,
            'github': proj.get('github', proj.get('github_url', '')),
            'bullets': bullets[:4],
        })

    # Achievements
    raw_ach = ed.get('achievements') or rd.get('achievements', []) or []
    achievements = [str(a) for a in raw_ach]

    # Education
    edu_list = rd.get('education', []) or []
    education: dict = {}
    if edu_list:
        e = edu_list[0]
        education = {
            'institution': e.get('institution', e.get('school', '')),
            'degree':      e.get('degree', ''),
            'dates':       e.get('year_range', e.get('dates', '')),
            'cgpa':        e.get('cgpa_or_percentage', e.get('cgpa', '')),
            'location':    e.get('location', ''),
        }

    # Stats
    stats = {
        'experiences':      max(1, len(experience) + 1),  # +1 for Upstride entry
        'projects':         len(projects),
        'cgpa':             _to_float(education.get('cgpa', 0)),
        'hackathon_wins':   len([a for a in achievements
                                 if 'win' in a.lower() or 'winner' in a.lower() or '1st' in a.lower()]),
    }

    # Title / domain
    domain = rd.get('domain', 'Software Engineer')

    return {
        'name':         name,
        'initials':     initials,
        'title':        domain,
        'location':     location,
        'phone':        phone,
        'email':        email,
        'linkedin':     linkedin,
        'github':       github,
        'about':        ed.get('objective') or rd.get('objective', ''),
        'languages':    languages,
        'frameworks':   frameworks,
        'tools':        tools,
        'experience':   experience,
        'projects':     projects,
        'achievements': achievements,
        'education':    education,
        'stats':        stats,
    }


def _to_float(val) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return 0.0


@router.post("/generate", response_class=HTMLResponse)
async def generate_portfolio(body: PortfolioRequest, user: dict = Depends(get_current_user)) -> str:
    await check_and_increment(user, "portfolio")
    theme = body.theme if body.theme in THEMES else 'blue'
    data = _build_portfolio_data(body)
    html = fill_portfolio(data, theme)
    return html


@router.get("/themes")
async def list_themes() -> dict:
    return {key: val['name'] for key, val in THEMES.items()}
