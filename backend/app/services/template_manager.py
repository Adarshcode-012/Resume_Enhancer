"""Template management — create, validate, and retrieve DOCX templates."""

import logging
from pathlib import Path

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger("polishcv.template_manager")

REQUIRED_PLACEHOLDERS = {
    "{{FULL_NAME}}",
    "{{EMAIL}}",
    "{{PHONE}}",
    "{{OBJECTIVE}}",
    "{{EDUCATION}}",
    "{{SKILLS}}",
    "{{PROJECTS}}",
    "{{EXPERIENCE}}",
}

BUILTIN_TEMPLATES = {
    "classic_pro": {
        "name": "Classic Professional",
        "description": "Single column with colored header bar",
        "filename": "classic_pro.docx",
    },
    "sidebar_split": {
        "name": "Sidebar Split",
        "description": "Two-column layout with contact sidebar",
        "filename": "sidebar_split.docx",
    },
    "minimal_lines": {
        "name": "Minimal Lines",
        "description": "Clean typography with accent underlines",
        "filename": "minimal_lines.docx",
    },
}


def _get_templates_dir() -> Path:
    """Get the templates directory."""
    return Path(__file__).parent.parent.parent / "templates"


def validate_template_placeholders(docx_path: Path) -> bool:
    """Check if a DOCX file contains required placeholder tokens."""
    try:
        doc = Document(docx_path)
        full_text = ""
        
        # Extract all text from paragraphs and tables
        for paragraph in doc.paragraphs:
            full_text += paragraph.text + " "
        
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    full_text += cell.text + " "
        
        # Check for at least 3 required placeholders
        found_count = sum(1 for ph in REQUIRED_PLACEHOLDERS if ph in full_text)
        return found_count >= 3
    except Exception as exc:
        logger.error("Error validating template: %s", exc)
        return False


def create_builtin_templates() -> None:
    """Create built-in DOCX templates if they don't exist."""
    templates_dir = _get_templates_dir()
    docx_dir = templates_dir / "docx"
    docx_dir.mkdir(parents=True, exist_ok=True)
    
    # Classic Professional
    classic_path = docx_dir / "classic_pro.docx"
    if not classic_path.exists():
        doc = Document()
        
        # Header section
        header = doc.add_paragraph()
        header.alignment = WD_ALIGN_PARAGRAPH.CENTER
        name_run = header.add_run("{{FULL_NAME}}")
        name_run.font.size = Pt(24)
        name_run.font.bold = True
        
        contact = doc.add_paragraph("{{EMAIL}} | {{PHONE}} | {{LINKEDIN}} | {{GITHUB}}")
        contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Objective
        doc.add_heading("OBJECTIVE", level=1)
        doc.add_paragraph("{{OBJECTIVE}}")
        
        # Skills
        doc.add_heading("SKILLS", level=1)
        doc.add_paragraph("{{SKILLS}}")
        
        # Experience
        doc.add_heading("EXPERIENCE", level=1)
        doc.add_paragraph("{{EXPERIENCE}}")
        
        # Projects
        doc.add_heading("PROJECTS", level=1)
        doc.add_paragraph("{{PROJECTS}}")
        
        # Education
        doc.add_heading("EDUCATION", level=1)
        doc.add_paragraph("{{EDUCATION}}")
        
        # Achievements
        doc.add_heading("ACHIEVEMENTS", level=1)
        doc.add_paragraph("{{ACHIEVEMENTS}}")
        
        # Certifications
        doc.add_heading("CERTIFICATIONS", level=1)
        doc.add_paragraph("{{CERTIFICATIONS}}")
        
        doc.save(classic_path)
        logger.info("Created template: %s", classic_path)
    
    # Sidebar Split
    sidebar_path = docx_dir / "sidebar_split.docx"
    if not sidebar_path.exists():
        doc = Document()
        
        # Title
        title = doc.add_paragraph("{{FULL_NAME}}")
        title.style = "Heading 1"
        
        # Create table for layout
        table = doc.add_table(rows=1, cols=2)
        table.autofit = False
        
        # Left sidebar
        left_cell = table.rows[0].cells[0]
        left_para = left_cell.paragraphs[0]
        left_para.add_run("CONTACT\n").bold = True
        left_cell.add_paragraph("{{EMAIL}}")
        left_cell.add_paragraph("{{PHONE}}")
        left_cell.add_paragraph("{{LINKEDIN}}")
        left_cell.add_paragraph("{{GITHUB}}")
        
        left_cell.add_paragraph("\nSKILLS\n").runs[0].bold = True
        left_cell.add_paragraph("{{SKILLS}}")
        
        # Right content
        right_cell = table.rows[0].cells[1]
        right_para = right_cell.paragraphs[0]
        right_para.add_run("OBJECTIVE\n").bold = True
        right_cell.add_paragraph("{{OBJECTIVE}}")
        
        right_cell.add_paragraph("\nEXPERIENCE\n").runs[0].bold = True
        right_cell.add_paragraph("{{EXPERIENCE}}")
        
        right_cell.add_paragraph("\nPROJECTS\n").runs[0].bold = True
        right_cell.add_paragraph("{{PROJECTS}}")
        
        right_cell.add_paragraph("\nEDUCATION\n").runs[0].bold = True
        right_cell.add_paragraph("{{EDUCATION}}")
        
        right_cell.add_paragraph("\nACHIEVEMENTS\n").runs[0].bold = True
        right_cell.add_paragraph("{{ACHIEVEMENTS}}")
        
        right_cell.add_paragraph("\nCERTIFICATIONS\n").runs[0].bold = True
        right_cell.add_paragraph("{{CERTIFICATIONS}}")
        
        doc.save(sidebar_path)
        logger.info("Created template: %s", sidebar_path)
    
    # Minimal Lines
    minimal_path = docx_dir / "minimal_lines.docx"
    if not minimal_path.exists():
        doc = Document()
        
        # Header
        name_para = doc.add_paragraph("{{FULL_NAME}}")
        name_para.style = "Heading 1"
        name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        contact_para = doc.add_paragraph("{{EMAIL}} | {{PHONE}} | {{LINKEDIN}} | {{GITHUB}}")
        contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Sections
        for section_name in ["OBJECTIVE", "SKILLS", "EXPERIENCE", "PROJECTS", "EDUCATION", "ACHIEVEMENTS", "CERTIFICATIONS"]:
            section_para = doc.add_paragraph()
            section_para.paragraph_format.space_before = Pt(12)
            section_run = section_para.add_run(section_name)
            section_run.font.bold = True
            section_run.font.size = Pt(11)
            
            # Add corresponding placeholder
            placeholder = f"{{{{{section_name}}}}}"
            content_para = doc.add_paragraph(placeholder)
            content_para.paragraph_format.left_indent = Pt(36)
        
        doc.save(minimal_path)
        logger.info("Created template: %s", minimal_path)


def get_builtin_template_path(template_id: str) -> Path | None:
    """Get the file path for a built-in template."""
    if template_id not in BUILTIN_TEMPLATES:
        return None
    filename = BUILTIN_TEMPLATES[template_id]["filename"]
    path = _get_templates_dir() / "docx" / filename
    return path if path.exists() else None


def get_custom_template_path(template_id: str) -> Path | None:
    """Get the file path for a custom template (stored in temp)."""
    from app.config import get_settings
    settings = get_settings()
    path = settings.temp_path / f"{template_id}.docx"
    return path if path.exists() else None
