"""Resume building and generation service."""

import io
import logging
import re
import uuid
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from app.models.generate import FinalResumeData, GeneratedResume
from app.services.template_renderer import TemplateRenderer
from app.config import get_settings
from app.utils.exceptions import PDFGenerationError

logger = logging.getLogger("polishcv.resume_builder")

# Hex color validation regex
HEX_COLOR_REGEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
DEFAULT_ACCENT_COLOR = "#1D9E75"


class ResumeBuilder:
    """Builds and generates resume documents (DOCX and PDF)."""

    async def build(
        self,
        final_data: FinalResumeData,
        template_choice: str,
        accent_color: str,
    ) -> GeneratedResume:
        """
        Build resume in DOCX and optionally PDF format.

        Args:
            final_data: Complete resume data
            template_choice: Format "builtin:{template_name}" or "custom:{template_id}"
            accent_color: Hex color code (e.g., "#1F2937")

        Returns:
            GeneratedResume with file IDs and format availability

        Raises:
            ValueError: If template or color is invalid
            RuntimeError: If generation fails
        """
        # Step 1: Validate and normalize accent color
        accent_color = _validate_accent_color(accent_color)

        # Step 2: Determine template source
        if template_choice.startswith("builtin:"):
            template_name = template_choice.split(":", 1)[1]
            has_html = True
            template_source = "builtin"
        elif template_choice.startswith("custom:"):
            template_id = template_choice.split(":", 1)[1]
            _validate_uuid(template_id)  # Prevent path traversal
            template_name = template_id
            has_html = False
            template_source = "custom"
        else:
            raise ValueError(f"Invalid template_choice format: {template_choice}")

        settings = get_settings()
        temp_dir = settings.temp_path

        try:
            # Step 3: Generate DOCX
            docx_path = await self._build_docx(
                template_name, final_data, accent_color, template_source
            )
            docx_id = str(uuid.uuid4())
            docx_dest = temp_dir / f"{docx_id}.docx"
            docx_path.rename(docx_dest)
            
            # Verify DOCX exists
            if not docx_dest.exists():
                raise RuntimeError(f"DOCX file not created at {docx_dest}")
            logger.info(f"Generated DOCX: {docx_dest}")

            # Step 4: Generate PDF (only if HTML template available)
            pdf_id = None
            if has_html:
                try:
                    pdf_path = await self._build_pdf(
                        template_name, final_data, accent_color
                    )
                    pdf_id = str(uuid.uuid4())
                    pdf_dest = temp_dir / f"{pdf_id}.pdf"
                    pdf_path.rename(pdf_dest)
                    
                    # Verify PDF exists before considering it generated
                    if not pdf_dest.exists():
                        logger.warning(f"PDF file not found at {pdf_dest} after rename, treating as failed")
                        pdf_id = None
                    else:
                        logger.info(f"Generated PDF: {pdf_dest}")
                except Exception as e:
                    logger.warning(f"PDF generation failed, continuing with DOCX only: {e}")
                    pdf_id = None

            logger.info(f"Resume generation complete - DOCX: {docx_id}, PDF: {pdf_id}, PDF available: {has_html and pdf_id is not None}")
            return GeneratedResume(
                docx_id=docx_id,
                pdf_id=pdf_id,
                pdf_available=has_html and pdf_id is not None,
            )

        except Exception as e:
            logger.error(f"Resume generation failed: {e}")
            raise RuntimeError(f"Failed to generate resume: {e}") from e

    async def _build_docx(
        self,
        template_name: str,
        final_data: FinalResumeData,
        accent_color: str,
        template_source: str,
    ) -> Path:
        """
        Generate DOCX file from scratch using python-docx.
        Replicates the original resume template formatting exactly.

        Args:
            template_name: Template identifier
            final_data: Resume data
            accent_color: Hex color (unused in builtin mode)
            template_source: "builtin" or "custom"

        Returns:
            Path to generated DOCX
        """
        settings = get_settings()
        temp_dir = settings.temp_path
        temp_dir.mkdir(parents=True, exist_ok=True)
        output_path = temp_dir / f"_{uuid.uuid4()}.docx"

        # Create new document
        doc = Document()
        
        # Set page margins to match template exactly
        section = doc.sections[0]
        section.top_margin = Inches(0.39375)
        section.bottom_margin = Inches(0.0)
        section.left_margin = Inches(0.30694444444444446)
        section.right_margin = Inches(0.4013888888888889)

        # Set default font
        style = doc.styles['Normal']
        style.font.name = 'Times New Roman'
        style.font.size = Pt(10.5)

        # HELPER FUNCTIONS - Using PT values (1pt = 12820 twips, so 9525 twips ≈ 0.74 inches)
        from docx.shared import Twips
        
        def add_section_header(doc, text):
            """Add section header: first letter 12pt bold + rest 9.5pt bold (no line)"""
            para = doc.add_paragraph()
            para.paragraph_format.space_before = Twips(9525)
            para.paragraph_format.space_after = Twips(0)
            if text:
                run1 = para.add_run(text[0])
                run1.bold = True
                run1.font.name = 'Times New Roman'
                run1.font.size = Pt(12)
                if len(text) > 1:
                    run2 = para.add_run(text[1:])
                    run2.bold = True
                    run2.font.name = 'Times New Roman'
                    run2.font.size = Pt(9.5)

        def set_font(run, name='Times New Roman', size=10.5, bold=False, italic=False):
            run.font.name = name
            run.font.size = Pt(size)
            run.bold = bold
            run.italic = italic

        def add_bullet_point(doc, text_parts):
            """text_parts: list of (text, is_bold) tuples"""
            para = doc.add_paragraph()
            para.paragraph_format.space_before = Pt(1)
            para.paragraph_format.space_after = Pt(1)
            para.paragraph_format.left_indent = Inches(0.2)
            bullet_run = para.add_run('•   ')
            set_font(bullet_run)
            for part_text, part_bold in text_parts:
                run = para.add_run(part_text)
                set_font(run, bold=part_bold)

        # SECTION 1: NAME AND LOCATION
        para = doc.add_paragraph(). Format: •   text"""
            para = doc.add_paragraph()
            para.paragraph_format.space_before = Twips(9525)
            para.paragraph_format.space_after = Twips(0)
            para.paragraph_format.left_indent = Inches(0.1)
            bullet_run = para.add_run('•   ')
            set_font(bullet_run)
            for part_text, part_bold in text_parts:
                run = para.add_run(part_text)
                set_font(run, bold=part_bold)
        
        def set_tab_stop_right(para, pos=9360):
            """Set right-aligned tab stop at position (default 9360 for dates)"""
            pPr = para._p.get_or_add_pPr()
            tabs = OxmlElement('w:tabs')
            tab = OxmlElement('w:tab')
            tab.set(qn('w:val'), 'right')
            tab.set(qn('w:pos'), str(pos))
            tabs.append(tab)
            pPr.append(tabsocation if hasattr(final_data.contact, 'location') else ''
        if location_text:
            tab_run = para.add_run('\t\t\t\t\t\t\t   \t')
            set_font(tab_run, size=10)
            loc_run = para.add_run(location_text)
            set_font(loc_run, size=10)
            
            # Set tab stop for right alignment
            pPr = para._p.get_or_add_pPr()
            tabs = OxmlElement('w:tabs')
            tab = OxmlElement('w:tab')
            tab.set(qn('w:val'), 'right')
            tab.set(qn('w:pos'), '9360')
            tabs.append(tab)
            pPr.append(tabs)

        # SECTION 2: CONTACT LINE
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(2)
        para.paragraph_format.space_after = Pt(4)
        
        contact_parts = []
        if final_data.contact.phone:
            contact_parts.append(final_data.contact.phone)
        if final_data.contact.email:
            contact_parts.append(final_data.contact.email)
        if final_data.contact.linkedin_url:
            contact_parts.append(final_data.contact.linkedin_url)
        if final_data.contact.github_url:
            contact_parts.append(final_data.contact.github_url)
        
        contact_run = para.add_run('        '.join(contact_parts))
        set_font(contact_run, size=10)
        add_horizontal_line(doc)

        # SECTION 3: ABOUT ME / OBJECTIVE
        if final_data.objective:
            add_section_header(doc, 'ABOUT ME')
            para = doc.add_paragraph()
            para.paragraph_format.space_before = Pt(2)
            para.paragraph_format.space_after = Pt(4)
            run = para.add_run(final_data.objective)
            set_font(run, size=10.5)

        # SECTION 4: EDUCATION
        if final_data.education:
            add_section_header(doc, 'EDUCATION')
            for edu in final_data.education:
                para = doc.add_paragraph()
                para.paragraph_format.space_before = Pt(2)
                para.paragraph_format.space_after = Pt(0)
                
                inst_name = edu.get('institution') or edu.get('school') or ''
                inst_run = para.add_run(inst_name)
                set_font(inst_run, bold=True)
                
                year = edu.get('year') or edu.get('year_range')
                if year:
                    tab_run = para.add_run('\t\t\t\t\t\t\t\t   \t')
                    set_font(tab_run, size=10)
                    year_run = para.add_run(str(year))
                    set_font(year_run, bold=True, size=10)
                    
                    pPr = para._p.get_or_add_pPr()
                    tabs = OxmlElement('w:tabs')
                    tab = OxmlElement('w:tab')
                    tab.set(qn('w:val'), 'right')
                    tab.set(qn('w:pos'), '9360')
                    tabs.append(tab)
                    pPr.append(tabs)
                
                para2 = doc.add_paragraph()
                para2.paragraph_format.space_before = Pt(0)
                para2.paragraph_format.space_after = Pt(4)
                degree = edu.get('degree', '')
                cgpa = edu.get('cgpa_or_percentage', '')
                deg_run = para2.add_run(degree)
                set_font(deg_run, size=10)
                if cgpa:
                    tab_run = para2.add_run('\t\t ')
                    set_font(tab_run, size=10)
                    cgpa_run = para2.add_run(f'CGPA: {cgpa}')
                    set_font(cgpa_run, size=10)

        # SECTION 5: SKILLS
        if final_data.skills:
            add_section_header(doc, 'SKILLS')
            skills_text = final_data.skills
            if isinstance(skills_text, list):
                skills_text = ', '.join(skills_text)
            
            lines = skills_text.split('\n')
            for line in lines:
                if not line.strip():
                    continue
                para = doc.add_paragraph()
                para.paragraph_format.space_before = Pt(1)
                para.paragraph_format.space_after = Pt(1)
                para.paragraph_format.left_indent = Inches(0.1)
                
                bullet_run = para.add_run('•   ')
                set_font(bullet_run)
                
                if ':' in line:
                    parts = line.split(':', 1)
                    label_run = para.add_run(parts[0] + ':')
                    set_font(label_run, bold=True, size=10.5)
                    tab_run = para.add_run('\t\t')
                    set_font(tab_run)
                    value_run = para.add_run(parts[1].strip())
                    set_font(value_run, size=10.5)
                else:
                    value_run = para.add_run(line.strip())
                    set_font(value_run, size=10.5)

        # SECTION 6: EXPERIENCE
        if final_data.experience:
            add_section_header(doc, 'EXPERIENCE')
            for exp in final_data.experience:
                role = exp.get('job_title') or exp.get('role') or ''
                company = exp.get('company', '')
                dates = exp.get('dates') or exp.get('duration') or ''
                bullets = exp.get('bullets', [])
                description = exp.get('description', '')
                tech_stack = exp.get('technologies') or exp.get('tech_stack') or ''
                
                para = doc.add_paragraph()
                para.paragraph_format.space_before = Pt(4)
                para.paragraph_format.space_after = Pt(0)
                para.paragraph_format.left_indent = Inches(0.1)
                
                role_run = para.add_run(role)
                set_font(role_run, bold=True)
                
                if dates:
                    tab_run = para.add_run('\t\t\t\t\t\t\t\t    ')
                    set_font(tab_run)
                    dates_run = para.add_run(dates)
                    set_font(dates_run, bold=True)
                    
                    pPr = para._p.get_or_add_pPr()
                    tabs = OxmlElement('w:tabs')
                    tab = OxmlElement('w:tab')
                    tab.set(qn('w:val'), 'right')
                    tab.set(qn('w:pos'), '9360')
                    tabs.append(tab)
                    pPr.append(tabs)
                
                if company:
                    para2 = doc.add_paragraph()
                    para2.paragraph_format.space_before = Pt(0)
                    para2.paragraph_format.space_after = Pt(2)
                    para2.paragraph_format.left_indent = Inches(0.1)
                    co_run = para2.add_run(company)
                    set_font(co_run, bold=True, italic=True, size=9.5)
                    if tech_stack:
                        sep_run = para2.add_run(' | ')
                        set_font(sep_run, size=9.5)
                        tech_run = para2.add_run(tech_stack)
                        set_font(tech_run, italic=True, size=9.5)
                
                if isinstance(bullets, list) and bullets:
                    for bullet in bullets:
                        if bullet.strip():
                            add_bullet_point(doc, [(bullet, False)])
                elif description:
                    sentences = [s.strip() for s in description.split('.') if s.strip()]
                    for sentence in sentences:
                        add_bullet_point(doc, [(sentence + '.', False)])

        # SECTION 7: PROJECTS
        if final_data.projects:
            add_section_header(doc, 'PROJECTS')
            for proj in final_data.projects:
                name = proj.get('name') or proj.get('title') or ''
                tech = proj.get('technologies') or proj.get('tech_stack') or ''
                desc = proj.get('description', '')
                
                para = doc.add_paragraph()
                para.paragraph_format.space_before = Pt(4)
                para.paragraph_format.space_after = Pt(2)
                para.paragraph_format.left_indent = Inches(0.1)
                
                name_run = para.add_run(name + ' ')
                set_font(name_run, bold=True)
                
                if tech:
                    sep_run = para.add_run('| ')
                    set_font(sep_run, size=9.5)
                    tech_run = para.add_run(tech)
                    set_font(tech_run, italic=True, size=9.0)
                
                if desc:
                    sentences = [s.strip() for s in desc.split('.') if s.strip()]
                    for sentence in sentences:
                        para_b = doc.add_paragraph()
                        para_b.paragraph_format.space_before = Pt(1)
                        para_b.paragraph_format.space_after = Pt(1)
                        para_b.paragraph_format.left_indent = Inches(0.35)
                        bullet_run = para_b.add_run('•   ')
                        set_font(bullet_run, size=10.5)
                        text_run = para_b.add_run(sentence + '.')
                        set_font(text_run, size=10.5)

        # SECTION 8: ACHIEVEMENTS / PUBLICATIONS
        achievements = getattr(final_data, 'achievements', [])
        if achievements:
            add_section_header(doc, 'PUBLICATION')
            for item in achievements:
                if not item.strip():
                    continue
                para = doc.add_paragraph()
                para.paragraph_format.space_before = Pt(1)
                para.paragraph_format.space_after = Pt(1)
                para.paragraph_format.left_indent = Inches(0.1)
                
                if ':' in item:
                    parts = item.split(':', 1)
                    label_run = para.add_run('•   ' + parts[0] + ':')
                    set_font(label_run, bold=True, size=10.5)
                    text_run = para.add_run(parts[1])
                    set_font(text_run, size=10.5)
                else:
                    bullet_run = para.add_run('•   ')
                    set_font(bullet_run, size=10.5)
                    text_run = para.add_run(item)
                    set_font(text_run, size=10.5)

        # SECTION 9: EXTRACURRICULAR / CERTIFICATIONS
        certifications = getattr(final_data, 'certifications', [])
        if certifications:
            add_section_header(doc, 'EXTRACURRICULAR')
            for item in certifications:
                if not item.strip():
                    continue
                para = doc.add_paragraph()
                para.paragraph_format.space_before = Pt(1)
                para.paragraph_format.space_after = Pt(1)
                para.paragraph_format.left_indent = Inches(0.1)
                
                if ':' in item:
                    parts = item.split(':', 1)
                    label_run = para.add_run('•   ' + parts[0] + ':')
                    set_font(label_run, bold=True, size=10.5)
                    text_run = para.add_run(' ' + parts[1].strip())
                    set_font(text_run, size=10.5)
                else:
                    bullet_run = para.add_run('•   ')
                    set_font(bullet_run, size=10.5)
                    text_run = para.add_run(item)
                    set_font(text_run, size=10.5)

        # SAVE
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_path))
        return output_path

    async def _build_pdf(
        self, template_name: str, final_data: FinalResumeData, accent_color: str
    ) -> Path:
        """
        Generate PDF file from HTML template using xhtml2pdf.

        Args:
            template_name: Template identifier
            final_data: Resume data
            accent_color: Hex color

        Returns:
            Path to generated PDF

        Raises:
            PDFGenerationError: If PDF conversion fails
        """
        try:
            from xhtml2pdf import pisa
        except ImportError as e:
            logger.error(f"xhtml2pdf not available: {e}")
            raise PDFGenerationError(
                "xhtml2pdf not installed. PDF generation requires: pip install xhtml2pdf"
            ) from e

        settings = get_settings()
        temp_dir = settings.temp_path
        temp_dir.mkdir(parents=True, exist_ok=True)

        # Render HTML
        resume_dict = {
            "full_name":   final_data.contact.full_name,
            "email":       final_data.contact.email,
            "phone":       final_data.contact.phone or "",
            "linkedin_url": final_data.contact.linkedin_url or "",
            "github_url":  final_data.contact.github_url or "",
            "objective":   final_data.objective,
            "skills":      final_data.skills or "",
            "education": [
                e.model_dump() for e in final_data.education
            ],
            "experience": [
                ex.model_dump() for ex in final_data.experience
            ],
            "projects": [
                p.model_dump() for p in final_data.projects
            ],
            "achievements": list(final_data.achievements or []),
            "certifications": list(
                final_data.certifications or []
            ),
        }

        renderer = TemplateRenderer()
        html_string = renderer.render_html(template_name, resume_dict, accent_color)

        # xhtml2pdf doesn't support CSS variables, so replace var(--accent) and var(--accent-light)
        # with actual color values
        html_string = html_string.replace("var(--accent)", accent_color)
        html_string = html_string.replace("var(--accent-light)", f"rgba({_hex_to_rgb(accent_color)}, 0.2)")

        # Ensure fonts use forward slashes for Windows compatibility
        templates_dir = Path(__file__).parent.parent.parent / "templates" / "html"
        html_string = html_string.replace(
            "{{FONT_PATH}}",
            templates_dir.as_posix()
        )

        try:
            # Create PDF with xhtml2pdf
            pdf_path = temp_dir / f"_{uuid.uuid4()}.pdf"
            buffer = io.BytesIO()
            
            logger.info(f"Starting PDF generation for template: {template_name}")
            pisa_status = pisa.CreatePDF(html_string, dest=buffer)
            
            if pisa_status.err:
                raise PDFGenerationError(f"PDF rendering failed with errors: {pisa_status.err}")

            # Write to disk
            buffer.seek(0)
            pdf_content = buffer.getvalue()
            logger.info(f"PDF buffer size: {len(pdf_content)} bytes")
            
            pdf_path.write_bytes(pdf_content)
            
            # Verify file was written
            if not pdf_path.exists():
                raise PDFGenerationError(f"PDF file was not created at {pdf_path}")
            
            actual_size = pdf_path.stat().st_size
            logger.info(f"Generated PDF at {pdf_path} (size: {actual_size} bytes)")
            return pdf_path

        except PDFGenerationError:
            raise
        except Exception as e:
            logger.error(f"xhtml2pdf PDF generation failed: {e}", exc_info=True)
            raise PDFGenerationError(f"PDF generation failed: {e}") from e


# ---- Utilities ---------------------------------------------------------------


def _validate_accent_color(color: str) -> str:
    """
    Validate and normalize accent color.

    Args:
        color: Hex color string

    Returns:
        Valid hex color or default

    Examples:
        _validate_accent_color("#1F2937") → "#1F2937"
        _validate_accent_color("invalid") → "#1D9E75"
    """
    if HEX_COLOR_REGEX.match(color):
        return color
    logger.warning(f"Invalid accent color '{color}', using default")
    return DEFAULT_ACCENT_COLOR


def _hex_to_rgb(hex_color: str) -> str:
    """
    Convert hex color to RGB tuple string.

    Args:
        hex_color: Hex color like "#1F2937"

    Returns:
        RGB string like "31, 41, 55"
    """
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        hex_color = "1D9E75"  # Fallback
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"{r}, {g}, {b}"


def _validate_uuid(value: str) -> None:
    """
    Validate that value is a valid UUID (prevent path traversal).

    Args:
        value: String to validate

    Raises:
        ValueError: If not a valid UUID format
    """
    try:
        uuid.UUID(value)
    except (ValueError, AttributeError):
        raise ValueError(f"Invalid UUID format: {value}")
