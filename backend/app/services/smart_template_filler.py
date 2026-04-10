"""Fills any .docx template with resume data using the
section map produced by SmartTemplateAnalyzer."""

import logging
import uuid
from pathlib import Path

from docx import Document
from docx.shared import Pt

from app.models.generate import FinalResumeData
from app.services.smart_template_analyzer import (
    TemplateMap, DocumentSection
)
from app.config import get_settings

logger = logging.getLogger("polishcv.smart_filler")


class SmartTemplateFiller:
    """Fills a .docx template with resume data.
    
    Preserves all original formatting — fonts, sizes,
    colors, spacing. Only replaces text content.
    """

    def fill(
        self,
        doc_path: Path,
        template_map: TemplateMap,
        resume_data: FinalResumeData,
        accent_color: str = "#1D9E75"
    ) -> Path:
        """Fill template with resume data, return output path."""
        settings = get_settings()
        doc = Document(str(doc_path))

        # Build content strings for each section
        content = self._build_content_strings(resume_data)

        # Fill each detected section
        for section in template_map.sections:
            if section.section_type == "unknown":
                continue
            if section.section_type == "section_header":
                continue  # Keep headers as-is

            para = doc.paragraphs[section.paragraph_index]
            replacement = content.get(section.section_type)

            if replacement is not None:
                self._replace_paragraph_text(
                    para, replacement
                )

        # Handle table-based layouts
        if template_map.has_table_layout:
            self._fill_tables(doc, template_map, content)

        # Save to temp
        output_id = str(uuid.uuid4())
        output_path = settings.temp_path / f"{output_id}.docx"
        doc.save(str(output_path))
        logger.info(f"Smart-filled template saved: {output_id}")
        return output_path

    def _build_content_strings(
        self, data: FinalResumeData
    ) -> dict[str, str]:
        """Convert FinalResumeData to plain text strings
        for each section type."""

        # Education block
        edu_lines = []
        for e in data.education:
            line = e.school
            if e.degree:
                line += f" — {e.degree}"
            if e.year:
                line += f" | {e.year}"
            edu_lines.append(line)
        education_text = "\n".join(edu_lines)

        # Experience block
        exp_lines = []
        for e in data.experience:
            header = e.company
            if e.job_title:
                header += f" — {e.job_title}"
            if e.dates:
                header += f" ({e.dates})"
            exp_lines.append(header)
            if e.bullets:
                for bullet in e.bullets:
                    exp_lines.append(f"• {bullet}")
        experience_text = "\n".join(exp_lines)

        # Projects block
        proj_lines = []
        for p in data.projects:
            proj_lines.append(p.name)
            if p.technologies:
                proj_lines.append(f"Tech: {p.technologies}")
            if p.description:
                for bullet in p.description.split("."):
                    bullet = bullet.strip()
                    if bullet:
                        proj_lines.append(f"• {bullet}")
        projects_text = "\n".join(proj_lines)

        # Achievements
        achievements_text = "\n".join(
            f"• {a}" for a in data.achievements if a
        )

        # Certifications
        certs_text = "\n".join(
            f"• {c}" for c in data.certifications if c
        )

        return {
            "name": data.contact.full_name,
            "contact": " | ".join(filter(None, [
                data.contact.email,
                data.contact.phone,
                data.contact.linkedin_url,
                data.contact.github_url,
            ])),
            "objective": data.objective,
            "education": education_text,
            "skills": data.skills,
            "experience": experience_text,
            "projects": projects_text,
            "achievements": achievements_text,
            "certifications": certs_text,
        }

    def _replace_paragraph_text(
        self, para, new_text: str
    ) -> None:
        """Replace paragraph text while preserving formatting.
        
        Keeps the style of the first run and clears others.
        This preserves font family, size, color from template.
        """
        if not para.runs:
            para.add_run(new_text)
            return

        # Preserve first run's formatting
        first_run = para.runs[0]
        first_run.text = new_text

        # Clear all other runs
        for run in para.runs[1:]:
            run.text = ""

    def _fill_tables(
        self,
        doc: Document,
        template_map: TemplateMap,
        content: dict[str, str]
    ) -> None:
        """Fill content inside table cells.
        
        Used for two-column and sidebar templates where
        content is placed inside table cells rather than
        regular paragraphs.
        """
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        text_lower = para.text.lower().strip()
                        if not text_lower:
                            continue

                        # Match cell content to section type
                        matched = None
                        for section_type, keywords in {
                            "name": ["name", "full name"],
                            "contact": ["contact", "email",
                                       "phone", "@"],
                            "objective": ["objective",
                                         "summary", "about"],
                            "education": ["education",
                                         "academic"],
                            "skills": ["skill", "technical"],
                            "experience": ["experience",
                                          "work"],
                            "projects": ["project"],
                            "achievements": ["achievement",
                                            "award"],
                        }.items():
                            if any(kw in text_lower
                                   for kw in keywords):
                                matched = section_type
                                break

                        if matched and matched in content:
                            self._replace_paragraph_text(
                                para, content[matched]
                            )
