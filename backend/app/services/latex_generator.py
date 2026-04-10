"""LaTeX resume generator — converts enhanced resume data to professional LaTeX code."""

import logging
from app.models.resume import EnhancedResumeData

logger = logging.getLogger("polishcv.latex_generator")


class LaTeXGenerator:
    """Generate professional LaTeX resume code from enhanced resume data."""

    # LaTeX preamble with modern styling
    PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[a4paper, margin=0.5in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{fontawesome5}
\usepackage{hyperref}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{tabularx}

% Color definitions
\definecolor{primary}{RGB}{0, 102, 204}
\definecolor{secondary}{RGB}{100, 100, 100}

% Disable page numbers
\pagestyle{empty}

% Custom commands
\newcommand{\sectiontitle}[1]{%
    \vspace{6pt}
    {\large\textbf{\textcolor{primary}{#1}}}
    \vspace{2pt}
    \hrule
    \vspace{6pt}
}

\newcommand{\subsectiontitle}[2]{%
    {\textbf{#1}} \hfill {\textcolor{secondary}{\textit{#2}}}
}

\newcommand{\bulletitem}[1]{%
    \item #1
}

\setlist[itemize]{leftmargin=*,noitemsep,topsep=2pt}

\begin{document}

"""

    ENDING = r"""\end{document}
"""

    @staticmethod
    def _escape_latex(text: str) -> str:
        """Escape special LaTeX characters."""
        replacements = {
            '&': r'\&',
            '%': r'\%',
            '$': r'\$',
            '#': r'\#',
            '_': r'\_',
            '{': r'\{',
            '}': r'\}',
            '~': r'\textasciitilde{}',
            '^': r'\^{}',
            '\\': r'\textbackslash{}',
        }
        result = text
        for old, new in replacements.items():
            result = result.replace(old, new)
        return result

    def generate(self, data: EnhancedResumeData, resume_data=None) -> str:
        """Generate complete LaTeX resume from EnhancedResumeData.

        Args:
            data: Enhanced resume data with all sections
            resume_data: Original resume data with contact info (optional)

        Returns:
            Complete LaTeX document as string
        """
        parts = [self.PREAMBLE]

        # Extract contact information from resume_data if available
        name = None
        email = None
        phone = None
        location = None
        linkedin_url = None
        github_url = None
        education = None

        if resume_data:
            if hasattr(resume_data, 'contact'):
                contact = resume_data.contact
                name = contact.full_name if hasattr(contact, 'full_name') else None
                email = contact.email if hasattr(contact, 'email') else None
                phone = contact.phone if hasattr(contact, 'phone') else None
                linkedin_url = contact.linkedin if hasattr(contact, 'linkedin') else None
                github_url = contact.github if hasattr(contact, 'github') else None
            if hasattr(resume_data, 'education'):
                education = resume_data.education

        # Header with name and contact
        if name:
            parts.append(self._generate_header(
                name=name,
                email=email,
                phone=phone,
                location=location,
                linkedin_url=linkedin_url,
                github_url=github_url
            ))

        # Objective
        if data.objective:
            parts.append(self._generate_objective(data.objective))

        # Skills
        if data.skills_formatted:
            parts.append(self._generate_skills(data.skills_formatted))

        # Education
        if education:
            parts.append(self._generate_education(education))

        # Experience
        if data.experience:
            parts.append(self._generate_experience(data.experience))

        # Projects
        if data.projects:
            parts.append(self._generate_projects(data.projects))

        # Achievements
        if data.achievements:
            parts.append(self._generate_achievements(data.achievements))

        parts.append(self.ENDING)
        return ''.join(parts)

    def _generate_header(self, name: str = "", email: str = "", phone: str = "", 
                        location: str = "", linkedin_url: str = "", github_url: str = "") -> str:
        """Generate contact header."""
        escaped_name = self._escape_latex(name)
        
        contact_parts = []
        if email:
            contact_parts.append(self._escape_latex(email))
        if phone:
            contact_parts.append(self._escape_latex(phone))
        if location:
            contact_parts.append(self._escape_latex(location))
        
        contact_line = r' $\cdot$ '.join(contact_parts)
        
        linkedin = ""
        github = ""
        if linkedin_url:
            linkedin = f"\\href{{{linkedin_url}}}{{\\faLinkedin}} "
        if github_url:
            github = f"\\href{{{github_url}}}{{\\faGithub}}"
        
        socials = f"{linkedin}{github}".strip()
        
        return f"""{{\\Large\\textbf{{{escaped_name}}}}}
\\vspace{{2pt}}
\\\\
{contact_line}
{f'\\\\' if socials else ''}
{socials}
\\vspace{{8pt}}

"""

    def _generate_objective(self, objective: str) -> str:
        """Generate objective section."""
        escaped = self._escape_latex(objective)
        return f"""\\sectiontitle{{ABOUT ME}}
{escaped}

"""

    def _generate_skills(self, skills_formatted: str) -> str:
        """Generate skills section."""
        lines = skills_formatted.strip().split('\n')
        skill_items = []
        
        for line in lines:
            if ':' in line:
                category, items = line.split(':', 1)
                escaped_category = self._escape_latex(category.strip())
                escaped_items = self._escape_latex(items.strip())
                skill_items.append(f"\\textbf{{{escaped_category}}}: {escaped_items}")
            else:
                escaped_line = self._escape_latex(line.strip())
                skill_items.append(escaped_line)
        
        skill_content = ' \\\\[4pt]\n'.join(skill_items)
        
        return f"""\\sectiontitle{{SKILLS}}
{skill_content}

"""

    def _generate_education(self, education: list) -> str:
        """Generate education section."""
        items = []
        for edu in education:
            # Access Pydantic model attributes
            institution = self._escape_latex(getattr(edu, 'institution', '') or '')
            degree = self._escape_latex(getattr(edu, 'degree', '') or '')
            year_range = self._escape_latex(getattr(edu, 'year_range', '') or '')
            cgpa = getattr(edu, 'cgpa_or_percentage', '') or ''
            
            items.append(f"\\subsectiontitle{{{institution}}}{{{year_range}}}")
            items.append(f"\\textit{{{degree}}}")
            if cgpa:
                items.append(f"GPA: {cgpa}")
            items.append("")
        
        content = '\n'.join(items)
        return f"""\\sectiontitle{{EDUCATION}}
{content}

"""

    def _generate_experience(self, experience: list) -> str:
        """Generate experience section."""
        items = ["\\sectiontitle{EXPERIENCE}"]
        
        for exp in experience:
            company = self._escape_latex(exp.company)
            role = self._escape_latex(exp.role)
            duration = self._escape_latex(exp.duration)
            
            items.append(f"\\subsectiontitle{{{company}}}{{{duration}}}")
            items.append(f"\\textit{{{role}}}")
            
            # Add bullets
            bullets = exp.description.split('\n') if exp.description else []
            bullets = [b.strip() for b in bullets if b.strip()]
            
            if bullets:
                items.append("\\begin{itemize}")
                for bullet in bullets:
                    escaped = self._escape_latex(bullet)
                    items.append(f"  \\bulletitem{{{escaped}}}")
                items.append("\\end{itemize}")
            
            items.append("")
        
        return '\n'.join(items) + '\n'

    def _generate_projects(self, projects: list) -> str:
        """Generate projects section."""
        items = ["\\sectiontitle{PROJECTS}"]
        
        for proj in projects:
            title = self._escape_latex(proj.title)
            tech = self._escape_latex(proj.tech_stack) if proj.tech_stack else ""
            
            items.append(f"\\textbf{{{title}}}")
            if tech:
                items.append(f"\\textcolor{{secondary}}{{\\textit{{{tech}}}}}")
            
            # Add bullets
            bullets = proj.description.split('\n') if proj.description else []
            bullets = [b.strip() for b in bullets if b.strip()]
            
            if bullets:
                items.append("\\begin{itemize}")
                for bullet in bullets:
                    escaped = self._escape_latex(bullet)
                    items.append(f"  \\bulletitem{{{escaped}}}")
                items.append("\\end{itemize}")
            
            items.append("")
        
        return '\n'.join(items) + '\n'

    def _generate_achievements(self, achievements: list) -> str:
        """Generate achievements section."""
        items = ["\\sectiontitle{ACHIEVEMENTS & RECOGNITION}"]
        
        items.append("\\begin{itemize}")
        for achievement in achievements:
            escaped = self._escape_latex(achievement)
            items.append(f"  \\bulletitem{{{escaped}}}")
        items.append("\\end{itemize}")
        
        return '\n'.join(items) + '\n'
