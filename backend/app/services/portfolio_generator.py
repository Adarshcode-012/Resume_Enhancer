"""
Portfolio Generator — fills portfolio/index.html template with candidate info.
No OpenAI calls — takes pre-structured data dict directly.
Supports 10 color themes.
"""

import os
import re

PORTFOLIO_TEMPLATE = os.path.join(os.path.dirname(__file__), '..', 'templates', 'portfolio', 'index.html')

# ── 10 Theme Colors ───────────────────────────────────────────────────────────

THEMES = {
    'blue': {
        'name': 'Ocean Blue',
        '--primary': '#2563eb',
        '--primary-light': '#60a5fa',
        '--secondary': '#f43f5e',
        '--accent': '#3b82f6',
        '--dark': '#eff6ff',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#dbeafe',
        '--text': '#1e3a5f',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #2563eb, #1d4ed8)',
        '--gradient-2': 'linear-gradient(135deg, #f43f5e, #e11d48)',
    },
    'purple': {
        'name': 'Royal Purple',
        '--primary': '#7c3aed',
        '--primary-light': '#a78bfa',
        '--secondary': '#f59e0b',
        '--accent': '#8b5cf6',
        '--dark': '#f5f3ff',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#ede9fe',
        '--text': '#2e1065',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #7c3aed, #6d28d9)',
        '--gradient-2': 'linear-gradient(135deg, #f59e0b, #d97706)',
    },
    'green': {
        'name': 'Emerald',
        '--primary': '#059669',
        '--primary-light': '#34d399',
        '--secondary': '#f43f5e',
        '--accent': '#10b981',
        '--dark': '#ecfdf5',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#d1fae5',
        '--text': '#064e3b',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #059669, #047857)',
        '--gradient-2': 'linear-gradient(135deg, #f43f5e, #e11d48)',
    },
    'cyber': {
        'name': 'Cyber',
        '--primary': '#6366f1',
        '--primary-light': '#818cf8',
        '--secondary': '#22d3ee',
        '--accent': '#a855f7',
        '--dark': '#f0f0ff',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#e0e7ff',
        '--text': '#1e1b4b',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #6366f1, #4f46e5)',
        '--gradient-2': 'linear-gradient(135deg, #22d3ee, #06b6d4)',
    },
    'rose': {
        'name': 'Rose',
        '--primary': '#e11d48',
        '--primary-light': '#fb7185',
        '--secondary': '#7c3aed',
        '--accent': '#f43f5e',
        '--dark': '#fff1f2',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#ffe4e6',
        '--text': '#4c0519',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #e11d48, #be123c)',
        '--gradient-2': 'linear-gradient(135deg, #7c3aed, #6d28d9)',
    },
    'orange': {
        'name': 'Sunset',
        '--primary': '#ea580c',
        '--primary-light': '#fb923c',
        '--secondary': '#3b82f6',
        '--accent': '#f97316',
        '--dark': '#fff7ed',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#ffedd5',
        '--text': '#431407',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #ea580c, #c2410c)',
        '--gradient-2': 'linear-gradient(135deg, #3b82f6, #2563eb)',
    },
    'teal': {
        'name': 'Teal',
        '--primary': '#0d9488',
        '--primary-light': '#2dd4bf',
        '--secondary': '#f43f5e',
        '--accent': '#14b8a6',
        '--dark': '#f0fdfa',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#ccfbf1',
        '--text': '#042f2e',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #0d9488, #0f766e)',
        '--gradient-2': 'linear-gradient(135deg, #f43f5e, #e11d48)',
    },
    'pink': {
        'name': 'Hot Pink',
        '--primary': '#db2777',
        '--primary-light': '#f472b6',
        '--secondary': '#8b5cf6',
        '--accent': '#ec4899',
        '--dark': '#fdf2f8',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#fce7f3',
        '--text': '#500724',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #db2777, #be185d)',
        '--gradient-2': 'linear-gradient(135deg, #8b5cf6, #7c3aed)',
    },
    'indigo': {
        'name': 'Deep Indigo',
        '--primary': '#4338ca',
        '--primary-light': '#818cf8',
        '--secondary': '#10b981',
        '--accent': '#6366f1',
        '--dark': '#eef2ff',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#e0e7ff',
        '--text': '#1e1b4b',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #4338ca, #3730a3)',
        '--gradient-2': 'linear-gradient(135deg, #10b981, #059669)',
    },
    'navy': {
        'name': 'Navy Gold',
        '--primary': '#1e40af',
        '--primary-light': '#60a5fa',
        '--secondary': '#f97316',
        '--accent': '#2563eb',
        '--dark': '#eff6ff',
        '--dark-card': '#ffffff',
        '--dark-lighter': '#dbeafe',
        '--text': '#1e3a5f',
        '--text-muted': '#6b7280',
        '--gradient-1': 'linear-gradient(135deg, #1e40af, #1e3a8a)',
        '--gradient-2': 'linear-gradient(135deg, #f97316, #ea580c)',
    },
}


def _apply_theme(html: str, theme_key: str) -> str:
    theme = THEMES.get(theme_key, THEMES['blue'])
    for var, value in theme.items():
        if var == 'name':
            continue
        html = re.sub(rf'({re.escape(var)}:\s*)[^;]+;', rf'\g<1>{value};', html)
    return html


def _build_experience_html(exp_list: list) -> str:
    upstride = {
        "role": "AI Engineer Intern",
        "company": "Upstride",
        "dates": "Present",
        "location": "Remote",
        "tech": ["Python", "CrewAI", "FastAPI", "LangChain", "OpenAI"],
        "bullets": [
            "Architecting multi-agent AI systems with CrewAI across 5+ specialized agents — 60% faster workflows",
            "Building FastAPI microservices processing 100+ automated document requests daily",
            "Developing LLM-powered automation pipelines eliminating 90% of manual HR effort",
        ]
    }
    all_exp = [upstride] + (exp_list or [])

    blocks = []
    for exp in all_exp[:4]:
        tech_spans = ''.join(f'<span>{t}</span>' for t in exp.get('tech', [])[:6])
        bullets_li = ''.join(f'<li>{b}</li>' for b in exp.get('bullets', [])[:4])
        loc = exp.get('location', '')
        date_loc = f"{exp.get('dates', '')} | {loc}" if loc else exp.get('dates', '')
        blocks.append(f"""
                <div class="exp-item fade-in">
                    <div class="exp-dot"></div>
                    <div class="exp-card">
                        <div class="exp-header">
                            <span class="exp-role">{exp.get('role', '')}</span>
                            <span class="exp-company">{exp.get('company', '')}</span>
                        </div>
                        <p class="exp-date">{date_loc}</p>
                        <div class="exp-tech">{tech_spans}</div>
                        <ul class="exp-points">{bullets_li}</ul>
                    </div>
                </div>""")
    return ''.join(blocks)


def _build_projects_html(projects: list) -> str:
    icons = [
        '<svg fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4"/></svg>',
        '<svg fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/></svg>',
        '<svg fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/></svg>',
        '<svg fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>',
    ]
    blocks = []
    for i, proj in enumerate(projects[:4]):
        icon = icons[i % len(icons)]
        tech_spans = ''.join(f'<span>{t}</span>' for t in proj.get('tech', [])[:5])
        bullets_p = ''.join(f'<p>{b}</p>' for b in proj.get('bullets', [])[:4])
        gh = proj.get('github', '')
        link_html = f'<a href="{gh}" target="_blank" style="color:var(--primary);font-size:0.85rem;font-weight:600;">View on GitHub →</a>' if gh else ''
        blocks.append(f"""
                <div class="project-card fade-in">
                    <div class="project-icon">{icon}</div>
                    <h3>{proj.get('name', '')}</h3>
                    <div class="project-tech">{tech_spans}</div>
                    <div class="project-description">{bullets_p}</div>
                    {link_html}
                </div>""")
    return ''.join(blocks)


def _build_achievements_html(achievements: list) -> str:
    icon = '<svg fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z"/></svg>'
    blocks = []
    for ach in achievements[:6]:
        if ' - ' in ach:
            title, desc = ach.split(' - ', 1)
        elif ': ' in ach:
            title, desc = ach.split(': ', 1)
        else:
            title, desc = ach, ''
        blocks.append(f"""
                <div class="achievement-card fade-in">
                    <div class="achievement-icon">{icon}</div>
                    <h4>{title.strip()}</h4>
                    <p>{desc.strip()}</p>
                </div>""")
    return ''.join(blocks)


def fill_portfolio(data: dict, theme_key: str = 'blue') -> str:
    template_path = os.path.normpath(PORTFOLIO_TEMPLATE)
    with open(template_path, 'r', encoding='utf-8') as f:
        html = f.read()

    name      = data.get('name', 'Developer')
    initials  = data.get('initials') or ''.join(w[0].upper() for w in name.split()[:2])
    title     = data.get('title', 'Software Developer')
    location  = data.get('location', '')
    phone     = data.get('phone', '')
    email     = data.get('email', '')
    linkedin  = data.get('linkedin', '')
    github    = data.get('github', '')
    about     = data.get('about', '')
    education = data.get('education', {})
    stats     = data.get('stats', {})

    # Theme
    html = _apply_theme(html, theme_key)

    # <title>
    html = html.replace('Jatin Dilip | Portfolio', f'{name} | Portfolio')

    # Logo
    html = html.replace('<div class="logo">JD</div>', f'<div class="logo">{initials}</div>')

    # Hero name
    html = html.replace('Jatin Dilip</span>', f'{name}</span>', 1)

    # Hero role (two possible encodings)
    html = html.replace('Backend &amp; Web Developer</p>', f'{title}</p>', 1)
    html = html.replace('Backend & Web Developer</p>', f'{title}</p>', 1)

    # Hero location — replace text node after the SVG
    html = re.sub(
        r'(class="location">.*?</svg>\s*)\n\s+[^\n<]+([\s\n]+</p>)',
        rf'\1\n                    {location}\2',
        html, count=1, flags=re.DOTALL
    )

    # Hero description
    html = re.sub(
        r'<p class="hero-description">.*?</p>',
        f'<p class="hero-description">{about}</p>',
        html, count=1, flags=re.DOTALL
    )

    # Phone
    if phone:
        html = re.sub(r'href="tel:[^"]*"', f'href="tel:{phone.replace(" ", "")}"', html)
        html = html.replace('+91 8667293993', phone)

    # Email
    if email:
        html = re.sub(r'href="mailto:[^"]*"', f'href="mailto:{email}"', html)
        html = html.replace('jatindilip25@gmail.com', email)

    # LinkedIn
    if linkedin:
        html = re.sub(r'href="https://linkedin\.com/in/jatin"', f'href="{linkedin}"', html)

    # GitHub
    if github:
        html = re.sub(r'href="https://github\.com/jatin"', f'href="{github}"', html)

    # Hero card — avatar initials + name + title
    html = html.replace('<div class="card-avatar">JD</div>', f'<div class="card-avatar">{initials}</div>')
    html = re.sub(
        r'(<div class="card-info">\s*<h3>)[^<]*(</h3>)',
        rf'\g<1>{name}\g<2>',
        html, count=1
    )
    html = re.sub(
        r'(<div class="card-info">.*?<p>)[^<]*(</p>)',
        rf'\g<1>{title}\g<2>',
        html, count=1, flags=re.DOTALL
    )

    # Stats counters
    exp_count  = stats.get('experiences', max(1, len(data.get('experience', [])) + 1))
    proj_count = stats.get('projects', len(data.get('projects', [])))
    cgpa       = stats.get('cgpa', 0)
    wins       = stats.get('hackathon_wins', 0)

    def replace_stat(html_str, old_count, label, new_count, is_decimal=False):
        decimal_attr = ' data-decimal="true"' if is_decimal else ''
        pattern = rf'data-count="{re.escape(str(old_count))}"(?:\s+data-decimal="true")?(>0</div>\s*<div class="label">{re.escape(label)})'
        return re.sub(pattern, f'data-count="{new_count}"{decimal_attr}\\1', html_str)

    html = replace_stat(html, '3', 'Experiences', exp_count)
    html = replace_stat(html, '2', 'Projects', proj_count)
    html = replace_stat(html, '9.54', 'CGPA', cgpa, is_decimal=True)
    html = replace_stat(html, '3', 'Hackathon Wins', wins)

    # Hero card stat values
    html = re.sub(
        r'(<div class="stat-value">)3(</div>\s*<div class="stat-label">Experiences)',
        rf'\g<1>{exp_count}\g<2>', html, count=1
    )
    html = re.sub(
        r'(<div class="stat-value">)2(</div>\s*<div class="stat-label">Projects)',
        rf'\g<1>{proj_count}\g<2>', html, count=1
    )

    # Hero card university short name
    inst_words = (education.get('institution', 'University') or 'University').split()
    inst_short = inst_words[0] if inst_words else 'Univ'
    html = re.sub(
        r'(<div class="stat-value">)SRM(</div>\s*<div class="stat-label">)',
        rf'\g<1>{inst_short}\g<2>', html, count=1
    )

    # Tech badges on hero card
    all_tech = (data.get('frameworks', []) + data.get('languages', []))[:5]
    if all_tech:
        badges = ''.join(f'<span class="tech-badge">{t}</span>' for t in all_tech)
        html = re.sub(
            r'<div class="tech-badges">.*?</div>',
            f'<div class="tech-badges">{badges}</div>',
            html, count=1, flags=re.DOTALL
        )

    # Float elements
    html = re.sub(r'(<span>)Full Stack(</span>)', rf'\g<1>{title.split("|")[0].strip()}\g<2>', html, count=1)
    html = re.sub(r'(<span>)3x Winner(</span>)', rf'\g<1>{wins}x Winner\g<2>', html, count=1)

    # Skills — Languages
    lang_items = ''.join(f'<span class="skill-item">{s}</span>' for s in data.get('languages', [])[:8])
    html = re.sub(
        r'(<h3>Languages</h3>\s*</div>\s*<div class="skills-list">).*?(</div>)',
        rf'\g<1>{lang_items}\g<2>',
        html, count=1, flags=re.DOTALL
    )

    # Skills — Frameworks & Libraries
    frame_items = ''.join(f'<span class="skill-item">{s}</span>' for s in data.get('frameworks', [])[:8])
    html = re.sub(
        r'(<h3>Frameworks(?:&amp;|&) Libraries</h3>\s*</div>\s*<div class="skills-list">).*?(</div>)',
        rf'\g<1>{frame_items}\g<2>',
        html, count=1, flags=re.DOTALL
    )

    # Skills — Tools & Technologies
    tool_items = ''.join(f'<span class="skill-item">{s}</span>' for s in data.get('tools', [])[:8])
    html = re.sub(
        r'(<h3>Tools(?:&amp;|&) Technologies</h3>\s*</div>\s*<div class="skills-list">).*?(</div>)',
        rf'\g<1>{tool_items}\g<2>',
        html, count=1, flags=re.DOTALL
    )

    # Experience timeline
    exp_html = _build_experience_html(data.get('experience', []))
    html = re.sub(
        r'<div class="exp-timeline">.*?</div>\s*</div>\s*</section>',
        f'<div class="exp-timeline">{exp_html}\n            </div>\n        </div>\n    </section>',
        html, count=1, flags=re.DOTALL
    )

    # Projects grid
    proj_html = _build_projects_html(data.get('projects', []))
    html = re.sub(
        r'<div class="projects-grid">.*?</div>\s*</div>\s*</section>',
        f'<div class="projects-grid">{proj_html}\n            </div>\n        </div>\n    </section>',
        html, count=1, flags=re.DOTALL
    )

    # Achievements grid
    if data.get('achievements'):
        ach_html = _build_achievements_html(data['achievements'])
        html = re.sub(
            r'<div class="achievements-grid">.*?</div>\s*</div>\s*</section>',
            f'<div class="achievements-grid">{ach_html}\n            </div>\n        </div>\n    </section>',
            html, count=1, flags=re.DOTALL
        )

    # Education
    if education:
        inst     = education.get('institution', '')
        degree   = education.get('degree', '')
        edudates = education.get('dates', '')
        edu_cgpa = education.get('cgpa', '')
        edu_loc  = education.get('location', '')
        dur = edudates
        if edu_cgpa:
            dur += f' | CGPA: {edu_cgpa}'
        if edu_loc:
            dur += f' | {edu_loc}'
        if inst:
            html = html.replace('SRM Institute of Science and Technology', inst, 1)
        if degree:
            html = re.sub(r'<p class="degree">.*?</p>', f'<p class="degree">{degree}</p>', html, count=1)
        if dur:
            html = re.sub(r'<p class="duration">.*?</p>', f'<p class="duration">{dur}</p>', html, count=1)

    # Footer
    html = re.sub(
        r'Crafted by <span class="brand">Jatin Dilip</span>',
        f'Crafted by <span class="brand">{name}</span>',
        html, count=1
    )

    return html
