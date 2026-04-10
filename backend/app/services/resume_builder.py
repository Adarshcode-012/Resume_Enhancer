"""Resume building and generation service.

Generates DOCX output that matches the original
Mamlesh_VA_Resume_AI.docx format exactly.
"""

import io
import logging
import re
import uuid
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, Twips, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from app.models.generate import FinalResumeData, GeneratedResume
from app.config import get_settings
from app.utils.exceptions import PDFGenerationError

logger = logging.getLogger("polishcv.resume_builder")

logger = logging.getLogger("polishcv.resume_builder")

HEX_COLOR_REGEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
DEFAULT_ACCENT_COLOR = "#1D9E75"

# ── Font sizes in half-points (w:sz units) ──────────────────
SZ_BODY       = "21"   # 10.5pt
SZ_HEADER1    = "24"   # 12pt   (first letter of section header)
SZ_HEADER_REST = "19"  # 9.5pt  (rest of section header)
SZ_COMPANY    = "19"   # 9.5pt
SZ_SMALL      = "20"   # 10pt   (name location, contact)


def _sz(pt_half: str):
    """Return a w:sz element with given half-point value."""
    el = OxmlElement("w:sz")
    el.set(qn("w:val"), pt_half)
    return el


def _szCs(pt_half: str):
    el = OxmlElement("w:szCs")
    el.set(qn("w:val"), pt_half)
    return el


def _rFonts():
    """Times New Roman rFonts element."""
    el = OxmlElement("w:rFonts")
    el.set(qn("w:ascii"), "Times New Roman")
    el.set(qn("w:hAnsi"), "Times New Roman")
    el.set(qn("w:cs"), "Times New Roman")
    return el


def _make_rPr(sz: str = SZ_BODY, bold: bool = False,
              italic: bool = False, extra: list = None):
    """Build a w:rPr element."""
    rPr = OxmlElement("w:rPr")
    rPr.append(_rFonts())
    if bold:
        b = OxmlElement("w:b")
        rPr.append(b)
    if italic:
        i = OxmlElement("w:i")
        rPr.append(i)
    rPr.append(_sz(sz))
    rPr.append(_szCs(sz))
    if extra:
        for el in extra:
            rPr.append(el)
    return rPr


def _add_run(para, text: str, sz: str = SZ_BODY,
             bold: bool = False, italic: bool = False,
             extra_rPr: list = None):
    """Add a formatted run to a paragraph via raw XML."""
    r = OxmlElement("w:r")
    rPr = _make_rPr(sz=sz, bold=bold, italic=italic,
                    extra=extra_rPr)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    if text and (text[0] == " " or text[-1] == " "):
        t.set("{http://www.w3.org/XML/1998/namespace}space",
              "preserve")
    r.append(t)
    para._p.append(r)
    return r


def _add_hyperlink(para, url: str, display: str,
                   suppress_style: bool = True):
    """
    Add a w:hyperlink element to a paragraph.

    suppress_style=True  → plain text colour, no underline
                           (matches LinkedIn/GitHub in original)
    suppress_style=False → uses Hyperlink character style
                           (matches email in original)
    """
    part = para.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/"
        "2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    hyperlink.set(qn("w:history"), "1")

    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rPr.append(_rFonts())

    if not suppress_style:
        # Email: use Hyperlink style (auto colour, no underline)
        rStyle = OxmlElement("w:rStyle")
        rStyle.set(qn("w:val"), "Hyperlink")
        rPr.insert(0, rStyle)
        color = OxmlElement("w:color")
        color.set(qn("w:val"), "auto")
        rPr.append(color)
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "none")
        rPr.append(u)
    # else: plain — inherits paragraph colour, no underline

    pos = OxmlElement("w:position")
    pos.set(qn("w:val"), "1")
    rPr.append(pos)

    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = display
    r.append(t)
    hyperlink.append(r)
    para._p.append(hyperlink)


def _pPr_tabs_pos479():
    """
    The two near-zero tab stops that appear on List Paragraph
    rows in the original document (pos=479, pos=480).
    """
    tabs = OxmlElement("w:tabs")
    t1 = OxmlElement("w:tab")
    t1.set(qn("w:val"), "left")
    t1.set(qn("w:pos"), "479")
    t2 = OxmlElement("w:tab")
    t2.set(qn("w:val"), "left")
    t2.set(qn("w:pos"), "480")
    tabs.append(t1)
    tabs.append(t2)
    return tabs


def _pPr_spacing_before(twips_val: int):
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:before"), str(twips_val))
    return sp


class ResumeBuilder:
    """Builds resume DOCX documents matching the original format."""

    async def build(
        self,
        final_data: FinalResumeData,
        template_choice: str,
        accent_color: str,
    ) -> GeneratedResume:
        accent_color = _validate_accent_color(accent_color)

        settings = get_settings()
        temp_dir = settings.temp_path

        try:
            docx_path = await self._build_docx(final_data)
            docx_id = str(uuid.uuid4())
            docx_dest = temp_dir / f"{docx_id}.docx"
            docx_path.rename(docx_dest)

            if not docx_dest.exists():
                raise RuntimeError(
                    f"DOCX not created at {docx_dest}"
                )
            logger.info(f"Generated DOCX: {docx_dest}")

            # PDF generation (optional, graceful failure)
            pdf_id = None
            if template_choice.startswith("builtin:"):
                try:
                    pdf_path = await self._build_pdf(
                        template_choice.split(":", 1)[1],
                        final_data,
                        accent_color,
                    )
                    pdf_id = str(uuid.uuid4())
                    pdf_dest = temp_dir / f"{pdf_id}.pdf"
                    pdf_path.rename(pdf_dest)
                    if not pdf_dest.exists():
                        pdf_id = None
                except Exception as e:
                    logger.warning(
                        f"PDF generation skipped: {e}"
                    )
                    pdf_id = None

            return GeneratedResume(
                docx_id=docx_id,
                pdf_id=pdf_id,
                pdf_available=(pdf_id is not None),
            )

        except Exception as e:
            logger.error(f"Resume generation failed: {e}")
            raise RuntimeError(
                f"Failed to generate resume: {e}"
            ) from e

    # ─────────────────────────────────────────────────────────
    async def _build_docx(
        self, final_data: FinalResumeData
    ) -> Path:
        settings = get_settings()
        temp_dir = settings.temp_path
        temp_dir.mkdir(parents=True, exist_ok=True)
        output_path = temp_dir / f"_{uuid.uuid4()}.docx"

        doc = Document()

        # ── Page setup: 0.6in margins all around ───────────
        section = doc.sections[0]
        section.top_margin    = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin   = Inches(0.6)
        section.right_margin  = Inches(0.6)

        # ── Font setup ─────────────────────────────────────
        style = doc.styles['Normal']
        style.font.name = 'Times New Roman'
        style.font.size = Pt(10.5)

        # ── Helper functions ───────────────────────────────

        def run(para, text, size=10.5, bold=False, italic=False):
            """Add a formatted run to a paragraph."""
            r = para.add_run(text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(size)
            r.bold = bold
            r.italic = italic
            return r

        def right_tab(para, pos=8640):
            """Add a right-aligned tab stop to paragraph."""
            pPr = para._p.get_or_add_pPr()
            tabs = OxmlElement('w:tabs')
            t = OxmlElement('w:tab')
            t.set(qn('w:val'), 'right')
            t.set(qn('w:pos'), str(pos))
            tabs.append(t)
            pPr.append(tabs)

        def hline(doc):
            """Add a horizontal line paragraph."""
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after  = Pt(1)
            pPr = p._p.get_or_add_pPr()
            pBdr = OxmlElement('w:pBdr')
            bot = OxmlElement('w:bottom')
            bot.set(qn('w:val'), 'single')
            bot.set(qn('w:sz'), '6')
            bot.set(qn('w:space'), '1')
            bot.set(qn('w:color'), '000000')
            pBdr.append(bot)
            pPr.append(pBdr)

        def section_header(doc, title):
            """Add a section header with first letter larger."""
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after  = Pt(2)
            if title:
                run(p, title[0], size=12, bold=True)
                if len(title) > 1:
                    run(p, title[1:], size=9.5, bold=True)
            hline(doc)

        def bullet(doc, text, indent=0.25):
            """Add a bullet point paragraph."""
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after  = Pt(1)
            p.paragraph_format.left_indent  = Inches(indent)
            p.paragraph_format.first_line_indent = Inches(-0.15)
            run(p, '\u2022   ', size=10.5)
            run(p, text, size=10.5)

        # ════════════════════════════════════════════════════
        # BLOCK 1 — NAME + LOCATION
        # ════════════════════════════════════════════════════
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(2)

        run(p, final_data.contact.full_name, size=14, bold=True)

        location = getattr(final_data.contact, 'location', '') or ''
        if location:
            right_tab(p, pos=8640)
            p.add_run('\t')
            run(p, location, size=10)

        # ════════════════════════════════════════════════════
        # BLOCK 2 — CONTACT LINE
        # ════════════════════════════════════════════════════
        contact_items = []
        if final_data.contact.phone:
            contact_items.append(final_data.contact.phone)
        if final_data.contact.email:
            contact_items.append(final_data.contact.email)
        if final_data.contact.linkedin_url:
            ln = final_data.contact.linkedin_url
            ln = ln.replace('https://', '').replace('http://', '')
            contact_items.append(ln)
        if final_data.contact.github_url:
            gh = final_data.contact.github_url
            gh = gh.replace('https://', '').replace('http://', '')
            contact_items.append(gh)

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(4)
        run(p, '               '.join(contact_items), size=9.5)

        # Add horizontal line after contact
        hline(doc)

        # ════════════════════════════════════════════════════
        # BLOCK 3 — ABOUT ME
        # ════════════════════════════════════════════════════
        if final_data.objective:
            section_header(doc, 'ABOUT ME')
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after  = Pt(4)
            run(p, final_data.objective, size=10.5)

        # ════════════════════════════════════════════════════
        # BLOCK 4 — EDUCATION
        # ════════════════════════════════════════════════════
        if final_data.education:
            section_header(doc, 'EDUCATION')
            for edu in final_data.education:
                school = edu.school or ''
                degree = edu.degree or ''
                year   = edu.year   or ''

                # Row 1: school name (bold) | year (right-aligned, bold)
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after  = Pt(0)
                run(p, school, bold=True)
                if year:
                    right_tab(p, 8640)
                    p.add_run('\t')
                    run(p, year, bold=True, size=10)

                # Row 2: degree
                p2 = doc.add_paragraph()
                p2.paragraph_format.space_before = Pt(0)
                p2.paragraph_format.space_after  = Pt(4)
                run(p2, degree, size=10)

        # ════════════════════════════════════════════════════
        # BLOCK 5 — SKILLS
        # ════════════════════════════════════════════════════
        if final_data.skills:
            section_header(doc, 'SKILLS')
            skills_text = final_data.skills
            if isinstance(skills_text, list):
                skills_text = ', '.join(str(s) for s in skills_text)

            for line in skills_text.split('\n'):
                line = line.strip()
                if not line:
                    continue
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after  = Pt(2)
                p.paragraph_format.left_indent  = Inches(0.15)

                if ':' in line:
                    label, value = line.split(':', 1)
                    run(p, label.strip() + ':', bold=True, size=10.5)
                    run(p, '  ' + value.strip(), size=10.5)
                else:
                    run(p, line, size=10.5)

        # ════════════════════════════════════════════════════
        # BLOCK 6 — EXPERIENCE
        # ════════════════════════════════════════════════════
        if final_data.experience:
            section_header(doc, 'EXPERIENCE')
            for exp in final_data.experience:
                job_title  = exp.job_title  or ''
                company    = exp.company    or ''
                dates      = exp.dates      or ''
                bullets_list = exp.bullets or []

                # Row 1: bold job title | bold dates (right-aligned)
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after  = Pt(0)
                run(p, job_title, bold=True)
                if dates:
                    right_tab(p, 8640)
                    p.add_run('\t')
                    run(p, dates, bold=True)

                # Row 2: bold-italic company
                if company:
                    p2 = doc.add_paragraph()
                    p2.paragraph_format.space_before = Pt(0)
                    p2.paragraph_format.space_after  = Pt(1)
                    run(p2, company, bold=True, italic=True, size=9.5)

                # Bullet rows
                for b in bullets_list:
                    b = b.strip()
                    if b:
                        bullet(doc, b, indent=0.25)

        # ════════════════════════════════════════════════════
        # BLOCK 7 — PROJECTS
        # ════════════════════════════════════════════════════
        if final_data.projects:
            section_header(doc, 'PROJECTS')
            for proj in final_data.projects:
                name         = proj.name         or ''
                technologies = proj.technologies or ''
                description  = proj.description  or ''

                # Row 1: bold name | italic tech
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after  = Pt(2)
                run(p, name, bold=True)
                if technologies:
                    run(p, ' | ', size=9.5)
                    run(p, technologies, italic=True, size=9.5)

                # Description: split on newline, each line as bullet
                if description:
                    for line in description.split('\n'):
                        line = line.strip()
                        if line:
                            bullet(doc, line, indent=0.25)

        # ════════════════════════════════════════════════════
        # BLOCK 8 — PUBLICATION (achievements)
        # ════════════════════════════════════════════════════
        if final_data.achievements:
            section_header(doc, 'PUBLICATION')
            for item in final_data.achievements:
                item = item.strip()
                if not item:
                    continue
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after  = Pt(2)
                if ':' in item:
                    label, rest = item.split(':', 1)
                    run(p, label.strip() + ': ', bold=True)
                    run(p, rest.strip())
                else:
                    run(p, '\u2022  ' + item)

        # ════════════════════════════════════════════════════
        # BLOCK 9 — EXTRACURRICULAR (certifications)
        # ════════════════════════════════════════════════════
        if final_data.certifications:
            section_header(doc, 'EXTRACURRICULAR')
            for item in final_data.certifications:
                item = item.strip()
                if not item:
                    continue
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after  = Pt(2)
                if ':' in item:
                    label, rest = item.split(':', 1)
                    run(p, label.strip() + ': ', bold=True)
                    run(p, rest.strip())
                else:
                    run(p, '\u2022  ' + item)

        # ── Save ────────────────────────────────────────────
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_path))
        logger.info(f'Saved DOCX: {output_path}')
        return output_path

    # ─────────────────────────────────────────────────────────
    async def _build_pdf(
        self,
        template_name: str,
        final_data: FinalResumeData,
        accent_color: str,
    ) -> Path:
        try:
            from xhtml2pdf import pisa
        except ImportError as e:
            raise PDFGenerationError(
                "xhtml2pdf not installed"
            ) from e

        from app.services.template_renderer import (
            TemplateRenderer,
        )

        settings = get_settings()
        temp_dir = settings.temp_path
        temp_dir.mkdir(parents=True, exist_ok=True)

        resume_dict = {
            "full_name": final_data.contact.full_name,
            "email": final_data.contact.email,
            "phone": final_data.contact.phone or "",
            "linkedin_url": (
                final_data.contact.linkedin_url or ""
            ),
            "github_url": (
                final_data.contact.github_url or ""
            ),
            "objective": final_data.objective,
            "skills": final_data.skills or "",
            "education": [
                e.model_dump()
                for e in final_data.education
            ],
            "experience": [
                ex.model_dump()
                for ex in final_data.experience
            ],
            "projects": [
                p.model_dump()
                for p in final_data.projects
            ],
            "achievements": list(
                final_data.achievements or []
            ),
            "certifications": list(
                final_data.certifications or []
            ),
        }

        renderer = TemplateRenderer()
        html = renderer.render_html(
            template_name, resume_dict, accent_color
        )

        def _hex_to_rgb(h: str) -> str:
            h = h.lstrip("#")
            r = int(h[0:2], 16)
            g = int(h[2:4], 16)
            b = int(h[4:6], 16)
            return f"{r}, {g}, {b}"

        html = html.replace("var(--accent)", accent_color)
        html = html.replace(
            "var(--accent-light)",
            f"rgba({_hex_to_rgb(accent_color)}, 0.2)",
        )
        templates_dir = (
            Path(__file__).parent.parent.parent
            / "templates" / "html"
        )
        html = html.replace(
            "{{FONT_PATH}}", templates_dir.as_posix()
        )

        pdf_path = temp_dir / f"_{uuid.uuid4()}.pdf"
        buf = io.BytesIO()
        status = pisa.CreatePDF(html, dest=buf)
        if status.err:
            raise PDFGenerationError(
                f"PDF rendering failed: {status.err}"
            )
        buf.seek(0)
        pdf_path.write_bytes(buf.getvalue())
        if not pdf_path.exists():
            raise PDFGenerationError(
                "PDF file not created"
            )
        return pdf_path


# ── Numbering injection ────────────────────────────────────

def _inject_numbering(doc: Document) -> None:
    """
    Inject two numbering definitions into the document:
      numId 1 → bullet list  (• symbol, for Skills)
      numId 8 → no-symbol list (for Experience title rows)

    This matches the numbering IDs used in the original
    document's XML.
    """
    from docx.opc.part import Part
    from docx.opc.packuri import PackURI
    from docx.oxml.parser import parse_xml
    import docx.opc.constants as opc_const

    numbering_xml = (
        '<?xml version="1.0" encoding="UTF-8" '
        'standalone="yes"?>'
        '<w:numbering '
        'xmlns:w="http://schemas.openxmlformats.org'
        '/wordprocessingml/2006/main">'

        # Abstract num 0 — bullet
        '<w:abstractNum w:abstractNumId="0">'
        '<w:multiLevelType w:val="hybridMultilevel"/>'
        '<w:lvl w:ilvl="0">'
        '<w:start w:val="1"/>'
        '<w:numFmt w:val="bullet"/>'
        '<w:lvlText w:val="\u2022"/>'
        '<w:lvlJc w:val="left"/>'
        '<w:pPr>'
        '<w:ind w:left="479" w:hanging="479"/>'
        '</w:pPr>'
        '<w:rPr>'
        '<w:rFonts w:ascii="Symbol" w:hAnsi="Symbol"'
        ' w:hint="default"/>'
        '</w:rPr>'
        '</w:lvl>'
        '</w:abstractNum>'

        # Abstract num 7 — no symbol (for exp title)
        '<w:abstractNum w:abstractNumId="7">'
        '<w:multiLevelType w:val="hybridMultilevel"/>'
        '<w:lvl w:ilvl="0">'
        '<w:start w:val="1"/>'
        '<w:numFmt w:val="bullet"/>'
        '<w:lvlText w:val=""/>'
        '<w:lvlJc w:val="left"/>'
        '<w:pPr>'
        '<w:ind w:left="479" w:hanging="479"/>'
        '</w:pPr>'
        '</w:lvl>'
        '</w:abstractNum>'

        # numId=1 → abstractNumId=0  (bullet)
        '<w:num w:numId="1">'
        '<w:abstractNumId w:val="0"/>'
        '</w:num>'

        # numId=8 → abstractNumId=7  (no symbol)
        '<w:num w:numId="8">'
        '<w:abstractNumId w:val="7"/>'
        '</w:num>'

        '</w:numbering>'
    )

    try:
        # Check if a numbering part already exists
        numbering_part = doc.part.numbering_part
        # If it does, we extend it instead of replacing
        nb = numbering_part._element
        existing = parse_xml(
            numbering_xml.encode("utf-8")
        )
        # Clear and replace with our version
        for child in list(nb):
            nb.remove(child)
        for child in list(existing):
            nb.append(child)
    except Exception:
        # No numbering part yet — create one
        try:
            nb_part = Part(
                PackURI("/word/numbering.xml"),
                "application/vnd.openxmlformats-"
                "officedocument.wordprocessingml"
                ".numbering+xml",
                numbering_xml.encode("utf-8"),
                doc.part.package,
            )
            doc.part.relate_to(
                nb_part,
                "http://schemas.openxmlformats.org"
                "/officeDocument/2006/relationships"
                "/numbering",
            )
        except Exception as e:
            logger.warning(
                f"Numbering injection failed: {e}. "
                "Skills bullets will be plain text."
            )


# ── Utilities ──────────────────────────────────────────────

def _validate_accent_color(color: str) -> str:
    if HEX_COLOR_REGEX.match(color):
        return color
    return DEFAULT_ACCENT_COLOR


def _validate_uuid(value: str) -> None:
    try:
        uuid.UUID(value)
    except (ValueError, AttributeError):
        raise ValueError(f"Invalid UUID: {value}")
