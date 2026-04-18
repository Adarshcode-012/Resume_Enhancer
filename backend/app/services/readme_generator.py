"""
README Generator — generates a GitHub profile README.md from structured resume data.
No OpenAI calls — takes pre-structured data dict directly.
"""

# Badge color map for common technologies
TECH_COLORS = {
    "python": ("Python", "3776AB", "python", "white"),
    "javascript": ("JavaScript", "F7DF1E", "javascript", "black"),
    "typescript": ("TypeScript", "007ACC", "typescript", "white"),
    "go": ("Go", "00ADD8", "go", "white"),
    "golang": ("Go", "00ADD8", "go", "white"),
    "java": ("Java", "ED8B00", "openjdk", "white"),
    "react": ("React", "20232A", "react", "61DAFB"),
    "fastapi": ("FastAPI", "009688", "fastapi", "white"),
    "flask": ("Flask", "000000", "flask", "white"),
    "nodejs": ("Node.js", "339933", "nodedotjs", "white"),
    "docker": ("Docker", "0DB7ED", "docker", "white"),
    "kubernetes": ("Kubernetes", "326CE5", "kubernetes", "white"),
    "aws": ("AWS", "FF9900", "amazonaws", "white"),
    "gcp": ("GCP", "4285F4", "googlecloud", "white"),
    "azure": ("Azure", "0089D6", "microsoftazure", "white"),
    "postgresql": ("PostgreSQL", "316192", "postgresql", "white"),
    "mongodb": ("MongoDB", "4EA94B", "mongodb", "white"),
    "redis": ("Redis", "DC382D", "redis", "white"),
    "git": ("Git", "F05032", "git", "white"),
    "linux": ("Linux", "FCC624", "linux", "black"),
    "tensorflow": ("TensorFlow", "FF6F00", "tensorflow", "white"),
    "pytorch": ("PyTorch", "EE4C2C", "pytorch", "white"),
    "openai": ("OpenAI", "412991", "openai", "white"),
    "langchain": ("LangChain", "1C3C3C", "chainlink", "white"),
    "crewai": ("CrewAI", "6C63FF", "robot", "white"),
    "sql": ("SQL", "4479A1", "mysql", "white"),
    "html": ("HTML5", "E34F26", "html5", "white"),
    "css": ("CSS3", "1572B6", "css3", "white"),
    "spring": ("Spring Boot", "6DB33F", "springboot", "white"),
    "terraform": ("Terraform", "7B42BC", "terraform", "white"),
    "grafana": ("Grafana", "F46800", "grafana", "white"),
    "prometheus": ("Prometheus", "E6522C", "prometheus", "white"),
}


def make_badge(tech: str) -> str:
    key = tech.lower().strip()
    if key in TECH_COLORS:
        name, color, logo, label = TECH_COLORS[key]
        return f"![{name}](https://img.shields.io/badge/{name.replace(' ', '+')}-{color}?style=for-the-badge&logo={logo}&logoColor={label})"
    safe = tech.replace(' ', '+').replace('-', '--')
    return f"![{tech}](https://img.shields.io/badge/{safe}-555555?style=for-the-badge)"


def generate_readme_content(data: dict) -> str:
    # Build badge strings for skills
    lang_badges  = ' '.join(make_badge(t) for t in data.get('languages', []))
    frame_badges = ' '.join(make_badge(t) for t in data.get('frameworks', []))
    tool_badges  = ' '.join(make_badge(t) for t in data.get('tools', []))

    # GitHub username extraction
    gh_raw = data.get('github', '')
    gh_user = gh_raw.replace('https://github.com/', '').replace('github.com/', '').strip('/') or 'username'

    # Typing SVG lines
    title_parts = data.get('title', 'Engineer | Builder').split('|')
    first_name = (data.get('name', '') or '').split()[0] if data.get('name') else ''
    typing_lines = [f"Hi%2C+I'm+{first_name}+👋"]
    typing_lines += [p.strip().replace(' ', '+') + '+🚀' for p in title_parts[:2]]
    typing_lines.append("Welcome+to+my+GitHub!")
    typing_str = ';'.join(typing_lines)

    # Upstride experience (always first)
    upstride_exp = {
        "role": "AI Engineer Intern",
        "company": "Upstride",
        "dates": "Present",
        "bullets": [
            "Architecting multi-agent AI systems with CrewAI across 5+ specialized agents — 60% faster workflows",
            "Building FastAPI microservices processing 100+ automated document requests daily",
            "Developing LLM-powered automation pipelines eliminating 90% of manual HR effort",
        ]
    }
    all_exp = [upstride_exp] + data.get('experience', [])

    # Build experience markdown
    exp_md = ""
    for exp in all_exp:
        exp_md += f"\n**{exp['role']}** @ **{exp['company']}** &nbsp;|&nbsp; *{exp['dates']}*\n"
        for b in exp.get('bullets', [])[:3]:
            exp_md += f"- {b}\n"

    # Build projects markdown
    proj_md = ""
    for proj in data.get('projects', [])[:4]:
        tech_badges = ' '.join(make_badge(t) for t in proj.get('tech', [])[:5])
        links = ""
        if proj.get('github'):
            links += f" [📂 Code]({proj['github']})"
        if proj.get('demo'):
            links += f" [🌐 Demo]({proj['demo']})"
        proj_md += f"\n#### 🔹 {proj['name']}\n> {proj.get('description', '')}\n\n{tech_badges}{links}\n"

    # Build connect badges
    connect = ""
    if data.get('linkedin'):
        li = data['linkedin'].replace('https://', '').replace('http://', '')
        connect += f"[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://{li}) "
    if data.get('email'):
        connect += f"[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:{data['email']}) "
    if gh_raw:
        connect += f"[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/{gh_user})"

    # Certifications
    certs_md = ''
    if data.get('certifications'):
        certs_md = '\n'.join(f'- 🎖️ {c}' for c in data['certifications'])

    # Extra
    extra_md = ''
    if data.get('extracurricular'):
        extra_md = '\n'.join(f'- ⚡ {e}' for e in data['extracurricular'][:5])

    readme = f"""<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=28&pause=1000&color=6C63FF&center=true&vCenter=true&width=700&height=70&lines={typing_str}" alt="Typing SVG" />

<br/>

![Profile Views](https://komarev.com/ghpvc/?username={gh_user}&color=6C63FF&style=for-the-badge)
[![GitHub followers](https://img.shields.io/github/followers/{gh_user}?style=for-the-badge&color=6C63FF)](https://github.com/{gh_user})

</div>

---

## 🧑‍💻 About Me

> {data.get('about', '')}

```python
developer = {{
    "name"     : "{data.get('name', '')}",
    "location" : "{data.get('location', '')}",
    "education": "{data.get('education', '')}",
    "focus"    : ["AI / ML", "Backend Systems", "Multi-Agent Architectures"],
    "currently": "Building AI agents @ Upstride 🚀",
}}
```

---

## 🛠️ Tech Stack

**Languages**
{lang_badges}

**Frameworks & AI**
{frame_badges}

**Tools & Cloud**
{tool_badges}

---

## 💼 Experience

{exp_md}

---

## 🚀 Projects

{proj_md}

---

## 📊 GitHub Stats

<div align="center">

<img height="180em" src="https://github-readme-stats.vercel.app/api?username={gh_user}&show_icons=true&theme=tokyonight&include_all_commits=true&count_private=true&hide_border=true"/>
<img height="180em" src="https://github-readme-stats.vercel.app/api/top-langs/?username={gh_user}&layout=compact&theme=tokyonight&hide_border=true&langs_count=8"/>

</div>

<div align="center">

[![GitHub Streak](https://streak-stats.demolab.com?user={gh_user}&theme=tokyonight&hide_border=true)](https://git.io/streak-stats)

</div>

---

## 🏆 GitHub Trophies

<div align="center">

[![trophy](https://github-profile-trophy.vercel.app/?username={gh_user}&theme=tokyonight&no-frame=true&row=1&column=7)](https://github.com/ryo-ma/github-profile-trophy)

</div>

---

## 📈 Contribution Graph

[![Activity Graph](https://github-readme-activity-graph.vercel.app/graph?username={gh_user}&theme=tokyo-night&hide_border=true)](https://github.com/ashutosh00710/github-readme-activity-graph)

---
"""

    if certs_md:
        readme += f"""
## 🎖️ Certifications

{certs_md}

---
"""
    if extra_md:
        readme += f"""
## ⚡ Extracurricular

{extra_md}

---
"""

    readme += f"""

## 🤝 Connect With Me

<div align="center">

{connect}

</div>

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=6C63FF&height=100&section=footer" />

*✨ Generated with ❤️ by Upstride AI Resume Builder*

</div>
"""
    return readme.strip()
