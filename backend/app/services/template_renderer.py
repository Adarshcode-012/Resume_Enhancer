"""Template rendering engine for DOCX and HTML resume generation."""

import html as html_lib
import logging
from pathlib import Path

from docx import Document

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent.parent.parent / "templates"
DOCX_TEMPLATES_DIR = TEMPLATES_DIR / "docx"
HTML_TEMPLATES_DIR = TEMPLATES_DIR / "html"

# Whitelist of allowed built-in template names
ALLOWED_BUILTIN_TEMPLATES = {"classic_pro", "sidebar_split", "minimal_lines"}


class TemplateRenderer:
    """Renders resume data into DOCX and HTML formats using templates."""

    @staticmethod
    def render_html(template_name: str, resume_data: dict, accent_color: str) -> str:
        """
        Render resume data into HTML.

        Args:
            template_name: "classic_pro", "sidebar_split", or "minimal_lines"
            resume_data: Resume data dict with keys like objective, skills_formatted, projects, etc.
            accent_color: Hex color code (e.g., "#1F2937")

        Returns:
            Rendered HTML string ready for PDF conversion

        Raises:
            FileNotFoundError: If template doesn't exist
            ValueError: If template_name is invalid or accent_color is invalid
        """
        # Validate template name against whitelist
        if template_name not in ALLOWED_BUILTIN_TEMPLATES:
            raise ValueError(f"Invalid template name: {template_name}")

        template_path = HTML_TEMPLATES_DIR / f"{template_name}.html"
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")

        # Load template
        html_content = template_path.read_text(encoding="utf-8")

        # Parse accent color to light variant (20% opacity)
        accent_light = _hex_to_rgba(accent_color, alpha=0.2)

        # Replace placeholders
        html_content = _replace_simple_placeholders(html_content, resume_data)
        html_content = html_content.replace("{{ACCENT_COLOR}}", accent_color)
        html_content = html_content.replace("{{ACCENT_COLOR_LIGHT}}", accent_light)

        # Render repeating sections
        html_content = _render_repeating_sections(html_content, resume_data)

        return html_content

    @staticmethod
    def render_docx(template_name: str, resume_data: dict, accent_color: str, output_path: Path) -> str:
        """
        Render resume data into DOCX.

        Args:
            template_name: "classic_pro", "sidebar_split", or "minimal_lines"
            resume_data: Resume data dict
            accent_color: Hex color code (not used in DOCX but kept for API consistency)
            output_path: Path where to save the rendered DOCX

        Returns:
            Path to the generated DOCX file

        Raises:
            FileNotFoundError: If template doesn't exist
            ValueError: If template_name is invalid
        """
        # Validate template name against whitelist
        if template_name not in ALLOWED_BUILTIN_TEMPLATES:
            raise ValueError(f"Invalid template name: {template_name}")

        template_path = DOCX_TEMPLATES_DIR / f"{template_name}.docx"
        if not template_path.exists():
            raise FileNotFoundError(f"DOCX template not found: {template_path}")

        # Load and clone template
        doc = Document(str(template_path))

        # Replace in all paragraphs
        for paragraph in doc.paragraphs:
            _replace_text_in_paragraph(paragraph, resume_data)

        # Replace in all table cells
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        _replace_text_in_paragraph(paragraph, resume_data)

        # Save to output path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_path))

        logger.info(f"Generated DOCX: {output_path}")
        return str(output_path)


# ---- Utilities ---------------------------------------------------------------


def _hex_to_rgba(hex_color: str, alpha: float = 1.0) -> str:
    """
    Convert hex color to rgba CSS value.

    Args:
        hex_color: Color in format "#RRGGBB"
        alpha: Alpha value 0-1

    Returns:
        CSS rgba() string
    """
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        hex_color = "1F2937"  # Fallback to default slate

    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    alpha_255 = int(alpha * 255)

    return f"rgba({r}, {g}, {b}, {alpha_255})"


def _replace_simple_placeholders(html: str, resume_data: dict) -> str:
    """Replace simple text placeholders like {{FULL_NAME}}, {{EMAIL}}, etc.
    
    All user-provided values are HTML-escaped to prevent XSS injection.
    """
    replacements = {
        "{{FULL_NAME}}": html_lib.escape(str(resume_data.get("full_name", "") or "")),
        "{{EMAIL}}": html_lib.escape(str(resume_data.get("email", "") or "")),
        "{{PHONE}}": html_lib.escape(str(resume_data.get("phone", "") or "")),
        "{{LINKEDIN}}": html_lib.escape(str(resume_data.get("linkedin_url", "") or "")),
        "{{GITHUB}}": html_lib.escape(str(resume_data.get("github_url", "") or "")),
        "{{OBJECTIVE}}": html_lib.escape(str(resume_data.get("objective", "") or "")),
    }

    for placeholder, value in replacements.items():
        html = html.replace(placeholder, value)

    return html


def _render_repeating_sections(html: str, resume_data: dict) -> str:
    """
    Handle repeating sections like projects, experience, etc.

    Expects HTML to have markers like:
    <!-- {{PROJECTS_BLOCK}} -->
    <div class="project-item">
      <h4>{{PROJECT_NAME}}</h4>
      <p>{{PROJECT_DESCRIPTION}}</p>
    </div>
    <!-- {{/PROJECTS_BLOCK}} -->
    """
    sections = {
        "PROJECTS": resume_data.get("projects", []),
        "EXPERIENCE": resume_data.get("experience", []),
        "EDUCATION": resume_data.get("education", []),  # Already a list of dicts
    }

    for section_name, items in sections.items():
        html = _render_section_block(html, section_name, items)

    return html


def _render_section_block(html: str, section_name: str, items: list) -> str:
    """
    Render a repeating section block.

    Args:
        html: HTML content
        section_name: Section name (e.g., "PROJECTS", "EXPERIENCE")
        items: List of item dicts to render

    Returns:
        HTML with rendered section
    """
    open_marker = "<!-- {{" + section_name + "_BLOCK}} -->"
    close_marker = "<!-- {{/" + section_name + "_BLOCK}} -->"

    start = html.find(open_marker)
    if start == -1:
        return html  # Section not found, skip

    end = html.find(close_marker)
    if end == -1:
        return html

    # Extract template between markers
    template_start = start + len(open_marker)
    template_html = html[template_start:end]

    # Render each item
    rendered_items = []
    for item in items:
        if not item:  # Skip empty items
            continue
        item_html = template_html
        # Replace item fields with HTML-escaped values
        for key, value in item.items():
            placeholder = f"{{{{{section_name.rstrip('S')}_{key.upper()}}}}}"
            # HTML-escape all user-provided values
            safe_value = html_lib.escape(str(value or ""))
            item_html = item_html.replace(placeholder, safe_value)
        rendered_items.append(item_html)

    # Replace entire block with rendered items
    block_html = "".join(rendered_items)
    result = html[:start] + block_html + html[end + len(close_marker) :]
    return result


def _replace_text_in_paragraph(paragraph, resume_data: dict) -> None:
    """Replace placeholders in a paragraph, handling split tokens across runs.
    
    python-docx splits text across multiple runs (e.g., {{FULL_NAME}} might be split as
    ["{{FULL", "_NAME}}"] across two runs). This function:
    1. Combines all text from runs
    2. Replaces all tokens
    3. Puts new text in first run, clears others
    
    Text values are NOT sanitized here (already sanitized by caller when needed).
    """
    if not paragraph.runs:
        return
    
    # Collect all text from all runs
    full_text = "".join(run.text for run in paragraph.runs)
    
    # Define all placeholder replacements
    replacements = {
        "{{FULL_NAME}}": str(
            resume_data.get("full_name", "") or ""
        ),
        "{{EMAIL}}": str(
            resume_data.get("email", "") or ""
        ),
        "{{PHONE}}": str(
            resume_data.get("phone", "") or ""
        ),
        "{{LINKEDIN}}": str(
            resume_data.get("linkedin_url", "") or ""
        ),
        "{{GITHUB}}": str(
            resume_data.get("github_url", "") or ""
        ),
        "{{OBJECTIVE}}": str(
            resume_data.get("objective", "") or ""
        ),

        # SHORT token names — match actual template files
        "{{SKILLS}}": _format_skills(
            resume_data.get("skills", "")
        ),
        "{{EDUCATION}}": _format_education(
            resume_data.get("education", [])
        ),
        "{{EXPERIENCE}}": _format_experience(
            resume_data.get("experience", [])
        ),
        "{{PROJECTS}}": _format_projects(
            resume_data.get("projects", [])
        ),
        "{{ACHIEVEMENTS}}": _format_list_block(
            resume_data.get("achievements", [])
        ),
        "{{CERTIFICATIONS}}": _format_list_block(
            resume_data.get("certifications", [])
        ),

        # Keep _BLOCK variants too for custom templates
        # that use the longer token names
        "{{SKILLS_BLOCK}}": _format_skills(
            resume_data.get("skills", "")
        ),
        "{{EDUCATION_BLOCK}}": _format_education(
            resume_data.get("education", [])
        ),
        "{{EXPERIENCE_BLOCK}}": _format_experience(
            resume_data.get("experience", [])
        ),
        "{{PROJECTS_BLOCK}}": _format_projects(
            resume_data.get("projects", [])
        ),
        "{{ACHIEVEMENTS_BLOCK}}": _format_list_block(
            resume_data.get("achievements", [])
        ),
        "{{CERTIFICATIONS_BLOCK}}": _format_list_block(
            resume_data.get("certifications", [])
        ),
        "{{EXTRAS_BLOCK}}": _format_list_block(
            resume_data.get("extras", [])
        ),
    }
    
    # Replace all tokens
    new_text = full_text
    for token, value in replacements.items():
        if token in new_text:
            new_text = new_text.replace(token, value or "")
    
    # If text changed, put it in first run and clear others
    if new_text != full_text:
        # Preserve formatting from first run
        paragraph.runs[0].text = new_text
        # Clear all other runs
        for run in paragraph.runs[1:]:
            run.text = ""


def _format_skills(skills) -> str:
    """Skills is already a formatted string with categories."""
    if not skills:
        return ""
    if isinstance(skills, list):
        return ", ".join(str(s) for s in skills if s)
    return str(skills)


def _format_education(education: list) -> str:
    """Format using EducationEntry fields:
    degree, school, year"""
    if not education:
        return ""
    lines = []
    for item in education:
        if not isinstance(item, dict):
            continue
        degree = item.get("degree", "")
        school = item.get("school", "")
        year   = item.get("year", "")

        line = ""
        if degree and school:
            line = f"{degree} — {school}"
        elif degree:
            line = degree
        elif school:
            line = school

        if year and line:
            line += f"  ({year})"
        elif year:
            line = year

        if line:
            lines.append(line)
    return "\n".join(lines)


def _format_experience(experience: list) -> str:
    """Format experience with proper bullet handling.
    Joins bullets correctly and handles description field."""
    if not experience:
        return ""
    lines = []
    for item in experience:
        if not isinstance(item, dict):
            continue
        job_title = item.get("job_title") or item.get("role") or ""
        company = item.get("company", "")
        dates = item.get("dates") or item.get("duration") or ""
        bullets = item.get("bullets", [])
        description = item.get("description", "")

        # Header line
        header = ""
        if job_title and company:
            header = f"{job_title} at {company}"
        elif job_title:
            header = job_title
        elif company:
            header = company

        if dates:
            header += f"  ({dates})"
        if header:
            lines.append(header)

        # Bullet points - prefer bullets array over description
        if isinstance(bullets, list) and bullets:
            for b in bullets:
                b = str(b).strip()
                if b:
                    lines.append(f"  • {b}")
        elif description:
            # For description, split by newlines or periods
            for sentence in description.split('\n'):
                s = sentence.strip()
                if s:
                    lines.append(f"  • {s}")

        lines.append("")  # blank line between entries
    return "\n".join(lines).strip()


def _format_projects(projects: list) -> str:
    """Format using ProjectEntry fields:
    name, technologies, description"""
    if not projects:
        return ""
    lines = []
    for item in projects:
        if not isinstance(item, dict):
            continue
        name         = item.get("name", "")
        technologies = item.get("technologies", "")
        description  = item.get("description", "")

        if name:
            lines.append(name)
        if technologies:
            lines.append(f"  Tech: {technologies}")
        if description:
            for bullet in description.split("."):
                bullet = bullet.strip()
                if bullet:
                    lines.append(f"  • {bullet}")
        lines.append("")  # blank line between entries
    return "\n".join(lines).strip()


def _format_list_block(items) -> str:
    """Format a plain list of strings.
    Used for achievements, certifications, extras."""
    if not items:
        return ""
    if isinstance(items, str):
        return items
    return "\n".join(
        f"• {str(i)}" for i in items if i
    )


# Keep old names as aliases so nothing else breaks
_format_skills_block         = _format_skills
_format_education_block      = _format_education
_format_experience_block     = _format_experience
_format_projects_block       = _format_projects
_format_achievements_block   = _format_list_block
_format_certifications_block = _format_list_block
_format_extras_block         = _format_list_block
