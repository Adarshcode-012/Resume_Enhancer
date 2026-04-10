"""LaTeX resume builder — converts enhanced resume data
into a complete compilable LaTeX document string."""

import re
from typing import Optional


def _escape(text: str) -> str:
    """Escape special LaTeX characters in plain text."""
    if not text:
        return ""
    replacements = [
        ("\\", r"\textbackslash{}"),
        ("&",  r"\&"),
        ("%",  r"\%"),
        ("$",  r"\$"),
        ("#",  r"\#"),
        ("_",  r"\_"),
        ("{",  r"\{"),
        ("}",  r"\}"),
        ("~",  r"\textasciitilde{}"),
        ("^",  r"\textasciicircum{}"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def _bold_asterisks(text: str) -> str:
    """
    Convert **word** markdown bold markers to LaTeX \textbf{}.
    Used for experience bullet points where the AI wraps
    key achievements in **double asterisks**.
    
    Order matters: escape the entire text first (which preserves *),
    then convert ** markers to \textbf{}.
    """
    # Escape entire text (preserves * since it's not in replacements)
    text = _escape(text)
    # Now convert ** markers to \textbf{} (content is already escaped)
    return re.sub(
        r"\*\*(.+?)\*\*",
        lambda m: r"\textbf{" + m.group(1) + r"}",
        text,
    )


def _make_url(raw: str, prefix: str = "https://") -> str:
    """Ensure a URL has a protocol prefix."""
    raw = raw.strip()
    if not raw:
        return ""
    if raw.startswith("http://") or raw.startswith("https://"):
        return raw
    return prefix + raw


def build_latex(data: dict) -> str:
    """
    Build a complete LaTeX document string from enhanced resume data.

    data keys expected:
      contact: {full_name, email, phone, linkedin_url, github_url, location}
      objective: str
      education: list of {school, degree, year, cgpa_or_percentage}
      skills: str  (newline-separated "Category: values" lines)
      experience: list of {job_title, company, dates, technologies,
                            location, bullets}
      projects: list of {name, technologies, github_url, description}
      achievements: list of str  ("Label: text" format)
      certifications: list of str  ("Label: text" format)
    """
    lines = []

    # ── Preamble ───────────────────────────────────────────
    lines.append(r"\documentclass[a4paper,10pt]{article}")
    lines.append(r"")
    lines.append(
        r"\usepackage[left=0.6in,right=0.6in,"
        r"top=0.6in,bottom=0.6in]{geometry}"
    )
    lines.append(r"\usepackage{enumitem}")
    lines.append(r"\usepackage{titlesec}")
    lines.append(r"\usepackage{tabularx}")
    lines.append(r"\usepackage{hyperref}")
    lines.append(r"")
    lines.append(r"% ---------- GLOBAL SETTINGS ----------")
    lines.append(r"\setlength{\parindent}{0pt}")
    lines.append(r"\setlength{\parskip}{0pt}")
    lines.append(r"")
    lines.append(
        r"\titleformat{\section}{\bfseries\uppercase}"
        r"{}{0em}{}[\titlerule]"
    )
    lines.append(r"\titlespacing{\section}{0pt}{6pt}{4pt}")
    lines.append(r"")
    lines.append(r"\newcommand{\resumeItem}[1]{\item #1}")
    lines.append(r"")
    lines.append(r"\newcommand{\resumeSubheading}[4]{")
    lines.append(r"\begin{tabularx}{\textwidth}{X r}")
    lines.append(r"\textbf{#1} & #2 \\")
    lines.append(r"\end{tabularx}")
    lines.append(r"#3 \hfill #4")
    lines.append(r"}")
    lines.append(r"")
    lines.append(r"% ---------- DOCUMENT ----------")
    lines.append(r"\begin{document}")
    lines.append(r"")

    contact = data.get("contact", {})
    full_name = _escape(contact.get("full_name", ""))
    location  = _escape(contact.get("location", ""))
    phone     = _escape(contact.get("phone", ""))
    email     = contact.get("email", "")
    linkedin  = contact.get("linkedin_url", "")
    github    = contact.get("github_url", "")

    # ── Header ─────────────────────────────────────────────
    lines.append(r"% ---------- HEADER ----------")
    lines.append(r"\begin{tabularx}{\textwidth}{X r}")
    name_cell = r"\textbf{\large " + full_name + r"}"
    loc_cell  = location if location else ""
    lines.append(name_cell + " & " + loc_cell + r" \\")
    lines.append(r"\end{tabularx}")
    lines.append(r"")
    lines.append(r"\vspace{2pt}")
    lines.append(r"")
    lines.append(r"\begin{tabularx}{\textwidth}{X}")

    contact_parts = []
    if phone:
        contact_parts.append(phone)
    if email:
        contact_parts.append(
            r"\href{mailto:" + email + r"}{" + _escape(email) + r"}"
        )
    if linkedin:
        url = _make_url(linkedin)
        display = _escape(
            linkedin.replace("https://", "").replace("http://", "")
        )
        contact_parts.append(
            r"\href{" + url + r"}{" + display + r"}"
        )
    if github:
        url = _make_url(github)
        display = _escape(
            github.replace("https://", "").replace("http://", "")
        )
        contact_parts.append(
            r"\href{" + url + r"}{" + display + r"}"
        )

    lines.append(
        r" \hspace{15pt} ".join(contact_parts)
    )
    lines.append(r"\end{tabularx}")
    lines.append(r"")

    # ── About Me ───────────────────────────────────────────
    objective = data.get("objective", "")
    if objective:
        lines.append(r"% ---------- ABOUT ----------")
        lines.append(r"\section*{ABOUT ME}")
        lines.append(_escape(objective))
        lines.append(r"")

    # ── Education ──────────────────────────────────────────
    education = data.get("education", [])
    if education:
        lines.append(
            r"% ---------- EDUCATION ----------"
        )
        lines.append(r"\section*{EDUCATION}")
        lines.append(r"")
        for edu in education:
            school = _escape(
                edu.get("school") or edu.get("institution") or ""
            )
            degree = _escape(edu.get("degree", ""))
            year   = _escape(
                edu.get("year") or edu.get("year_range") or ""
            )
            cgpa   = _escape(
                edu.get("cgpa_or_percentage", "")
            )

            # Use resumeSubheading: school, year, degree, cgpa
            degree_line = degree
            if cgpa:
                degree_line += ", CGPA: " + cgpa
            
            lines.append(r"\resumeSubheading")
            lines.append(r"{" + school + r"}{" + year + r"}")
            lines.append(r"{" + degree_line + r"}{}")
            lines.append(r"")

    # ── Skills ─────────────────────────────────────────────
    skills_raw = data.get("skills", "")
    if isinstance(skills_raw, list):
        skills_raw = "\n".join(skills_raw)
    skill_lines = [l.strip() for l in skills_raw.split("\n")
                   if l.strip()]
    if skill_lines:
        lines.append(
            r"% ---------- SKILLS ----------"
        )
        lines.append(r"\section*{SKILLS}")
        lines.append(r"")
        lines.append(
            r"\begin{itemize}[leftmargin=*, itemsep=2pt]"
        )
        for sl in skill_lines:
            if ":" in sl:
                label, rest = sl.split(":", 1)
                lines.append(
                    r"\resumeItem{\textbf{"
                    + _escape(label.strip())
                    + r":} "
                    + _escape(rest.strip())
                    + r"}"
                )
            else:
                lines.append(r"\resumeItem{" + _escape(sl) + r"}")
        lines.append(r"\end{itemize}")
        lines.append(r"")

    # ── Experience ─────────────────────────────────────────
    experience = data.get("experience", [])
    if experience:
        lines.append(
            r"% ---------- EXPERIENCE ----------"
        )
        lines.append(r"\section*{EXPERIENCE}")
        lines.append(r"")
        for exp in experience:
            role    = _escape(
                exp.get("job_title") or exp.get("role") or ""
            )
            company = _escape(exp.get("company", ""))
            dates   = _escape(
                exp.get("dates") or exp.get("duration") or ""
            )
            tech    = _escape(
                exp.get("technologies")
                or exp.get("tech_stack") or ""
            )
            loc     = _escape(
                exp.get("location", "")
            )
            bullets = exp.get("bullets", [])
            desc    = exp.get("description", "")

            # Build company line: Company | tech \hfill location
            company_line = company
            if tech:
                company_line += " | " + tech
            if loc:
                company_line += r" \hfill " + loc
            
            # Use resumeSubheading: role, dates, company_tech, location
            lines.append(r"\resumeSubheading")
            lines.append(r"{" + role + r"}{" + dates + r"}")
            lines.append(r"{" + company_line + r"}{}")
            lines.append(r"")

            # Collect bullet lines
            bullet_lines = []
            if isinstance(bullets, list) and bullets:
                for b in bullets:
                    for ln in str(b).split("\n"):
                        ln = ln.strip()
                        if ln:
                            bullet_lines.append(ln)
            elif desc:
                for ln in str(desc).split("\n"):
                    ln = ln.strip()
                    if ln:
                        bullet_lines.append(ln)

            if bullet_lines:
                lines.append(
                    r"\begin{itemize}[leftmargin=*, itemsep=2pt]"
                )
                for bl in bullet_lines:
                    lines.append(
                        r"\resumeItem{" + _bold_asterisks(bl) + r"}"
                    )
                lines.append(r"\end{itemize}")
                lines.append(r"")

    # ── Projects ───────────────────────────────────────────
    projects = data.get("projects", [])
    if projects:
        lines.append(
            r"% ---------- PROJECTS ----------"
        )
        lines.append(r"\section*{PROJECTS}")
        lines.append(r"")
        for proj in projects:
            name    = _escape(
                proj.get("name") or proj.get("title") or ""
            )
            tech    = _escape(
                proj.get("technologies")
                or proj.get("tech_stack") or ""
            )
            gh      = proj.get("github_url", "")
            desc    = proj.get("description", "")

            # Build title line: name | tech | GitHub
            title_parts = [name]
            if tech:
                title_parts.append(tech)
            if gh:
                url = _make_url(gh)
                title_parts.append(
                    r"\href{" + url + r"}{GitHub}"
                )
            lines.append(
                r"\textbf{" + " | ".join(title_parts) + r"}"
            )
            lines.append(r"")

            # Collect project bullet lines
            proj_bullet_lines = []
            for ln in str(desc).split("\n"):
                ln = ln.strip()
                if ln:
                    proj_bullet_lines.append(ln)

            if proj_bullet_lines:
                lines.append(
                    r"\begin{itemize}[leftmargin=*, itemsep=2pt]"
                )
                for bl in proj_bullet_lines:
                    lines.append(
                        r"\resumeItem{" + _bold_asterisks(bl) + r"}"
                    )
                lines.append(r"\end{itemize}")
                lines.append(r"")

    # ── Publication ────────────────────────────────────────
    achievements = data.get("achievements", [])
    if achievements:
        lines.append(
            r"% ---------- PUBLICATION ----------"
        )
        lines.append(r"\section*{PUBLICATION}")
        lines.append(r"")
        lines.append(
            r"\begin{itemize}[leftmargin=*, itemsep=2pt]"
        )
        for item in achievements:
            item = str(item).strip()
            if not item:
                continue
            if ":" in item:
                label, rest = item.split(":", 1)
                lines.append(
                    r"\resumeItem{\textbf{"
                    + _escape(label.strip())
                    + r":} "
                    + _escape(rest.strip())
                    + r"}"
                )
            else:
                lines.append(r"\resumeItem{" + _escape(item) + r"}")
        lines.append(r"\end{itemize}")
        lines.append(r"")

    # ── Extracurricular ────────────────────────────────────
    certifications = data.get("certifications", [])
    if certifications:
        lines.append(
            r"% ---------- EXTRACURRICULAR ----------"
        )
        lines.append(r"\section*{EXTRACURRICULAR}")
        lines.append(r"")
        lines.append(
            r"\begin{itemize}[leftmargin=*, itemsep=2pt]"
        )
        for item in certifications:
            item = str(item).strip()
            if not item:
                continue
            if ":" in item:
                label, rest = item.split(":", 1)
                lines.append(
                    r"\resumeItem{\textbf{"
                    + _escape(label.strip())
                    + r":} "
                    + _escape(rest.strip())
                    + r"}"
                )
            else:
                lines.append(r"\resumeItem{" + _escape(item) + r"}")
        lines.append(r"\end{itemize}")
        lines.append(r"")

    lines.append(r"\end{document}")

    return "\n".join(lines)
