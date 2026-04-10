"""Smart template analysis — detects structure of any
.docx file and maps resume data to correct positions."""

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from docx import Document
from docx.oxml.ns import qn
from openai import AsyncOpenAI
from httpx import Timeout

from app.config import get_settings

logger = logging.getLogger("polishcv.smart_template")


# ── Section types the analyzer can detect ─────────────────

SECTION_TYPES = [
    "name",           # Full name / title block
    "contact",        # Email, phone, LinkedIn, GitHub
    "objective",      # Summary / About me / Objective
    "education",      # Education block
    "skills",         # Skills / Technical skills
    "experience",     # Work experience / Internships
    "projects",       # Projects
    "achievements",   # Achievements / Awards
    "certifications", # Certifications
    "extras",         # Extra-curricular / Activities
    "section_header", # A heading with no content yet
    "unknown",        # Cannot classify
]


@dataclass
class DocumentSection:
    """Represents one detected section in the template."""
    paragraph_index: int      # position in doc.paragraphs
    section_type: str         # one of SECTION_TYPES
    original_text: str        # what was in the template
    style_name: str           # paragraph style name
    is_header: bool           # True if this is a heading
    font_size: Optional[float]
    is_bold: bool
    alignment: str


@dataclass
class TemplateMap:
    """Complete mapping of a template document."""
    sections: list[DocumentSection]
    has_table_layout: bool    # True if uses tables for layout
    has_two_columns: bool     # True if two-column layout
    detected_sections: list[str]  # which section types found
    confidence: float         # 0.0 to 1.0


class SmartTemplateAnalyzer:
    """Analyzes any .docx file and maps it to resume sections."""

    def analyze(self, doc_path: Path) -> TemplateMap:
        """Parse document structure without AI.
        
        Extracts paragraph metadata, styles, and makes
        rule-based guesses about section types.
        Rule-based first — AI only for ambiguous cases.
        """
        doc = Document(str(doc_path))
        sections = []

        for i, para in enumerate(doc.paragraphs):
            text = para.text.strip()

            # Get font info safely
            font_size = None
            is_bold = False
            try:
                if para.runs:
                    run = para.runs[0]
                    if run.font.size:
                        font_size = run.font.size.pt
                    is_bold = bool(run.bold)
            except Exception:
                pass

            # Get alignment
            try:
                alignment = str(para.alignment) if para.alignment else "left"
            except Exception:
                alignment = "left"

            # Rule-based section type detection
            section_type = self._classify_paragraph(
                text=text,
                style_name=para.style.name,
                font_size=font_size,
                is_bold=is_bold,
                index=i,
                total=len(doc.paragraphs)
            )

            sections.append(DocumentSection(
                paragraph_index=i,
                section_type=section_type,
                original_text=text,
                style_name=para.style.name,
                is_header=para.style.name.startswith("Heading"),
                font_size=font_size,
                is_bold=is_bold,
                alignment=alignment,
            ))

        # Check for table-based layout
        has_table_layout = len(doc.tables) > 0
        has_two_columns = self._detect_two_columns(doc)

        detected = list({s.section_type for s in sections
                        if s.section_type != "unknown"})

        # Confidence: how many expected sections found
        expected = {"name", "contact", "education",
                    "skills", "experience"}
        found_expected = expected.intersection(set(detected))
        confidence = len(found_expected) / len(expected)

        return TemplateMap(
            sections=sections,
            has_table_layout=has_table_layout,
            has_two_columns=has_two_columns,
            detected_sections=detected,
            confidence=confidence,
        )

    def _classify_paragraph(
        self,
        text: str,
        style_name: str,
        font_size: Optional[float],
        is_bold: bool,
        index: int,
        total: int,
    ) -> str:
        """Rule-based classification — no API call needed."""

        if not text:
            return "unknown"

        text_lower = text.lower()

        # First paragraph + large font + bold = likely name
        if index == 0 and (font_size and font_size >= 14 or is_bold):
            return "name"

        # Contact indicators
        contact_signals = [
            "@", "linkedin", "github", "phone", "tel:",
            "mobile", "+91", "+1", "email", "portfolio",
            "http", "www."
        ]
        if any(sig in text_lower for sig in contact_signals):
            return "contact"

        # Section headers by keyword
        section_keywords = {
            "objective": [
                "objective", "summary", "about me",
                "about", "profile", "career objective",
                "professional summary"
            ],
            "education": [
                "education", "academic", "qualification",
                "degree", "university", "college", "school"
            ],
            "skills": [
                "skill", "technical", "technology",
                "tools", "languages", "frameworks",
                "competencies", "expertise"
            ],
            "experience": [
                "experience", "work", "employment",
                "internship", "career", "professional",
                "job history", "work history"
            ],
            "projects": [
                "project", "portfolio", "work sample",
                "personal project", "academic project"
            ],
            "achievements": [
                "achievement", "award", "honor",
                "accomplishment", "recognition",
                "distinction", "prize"
            ],
            "certifications": [
                "certification", "certificate", "course",
                "training", "license", "credential"
            ],
            "extras": [
                "extra", "activity", "volunteer",
                "leadership", "club", "society",
                "co-curricular", "interests", "hobbies"
            ],
        }

        for section_type, keywords in section_keywords.items():
            if any(kw in text_lower for kw in keywords):
                # If it's a heading style or bold short text
                # it's a section header
                if (style_name.startswith("Heading")
                        or (is_bold and len(text) < 40)):
                    return "section_header"
                return section_type

        return "unknown"

    def _detect_two_columns(self, doc: Document) -> bool:
        """Check if document uses two-column section layout."""
        try:
            for section in doc.sections:
                cols = section._sectPr.find(
                    qn('w:cols')
                )
                if cols is not None:
                    num = cols.get(qn('w:num'))
                    if num and int(num) > 1:
                        return True
        except Exception:
            pass
        return False

    async def ai_enhance_mapping(
        self,
        template_map: TemplateMap,
        doc_path: Path
    ) -> TemplateMap:
        """Use GPT-4o-mini to improve low-confidence mappings.
        
        Only called when rule-based confidence < 0.6.
        Costs one API call per low-confidence template.
        """
        if template_map.confidence >= 0.6:
            return template_map  # Rule-based was good enough

        settings = get_settings()
        client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            timeout=Timeout(30.0)
        )

        # Build a compact representation for the AI
        para_summary = []
        for s in template_map.sections[:50]:  # max 50 paras
            if s.original_text:
                para_summary.append({
                    "index": s.paragraph_index,
                    "text": s.original_text[:100],
                    "bold": s.is_bold,
                    "font_size": s.font_size,
                    "style": s.style_name,
                    "current_guess": s.section_type,
                })

        prompt = f"""You are analyzing a resume template document.
Below are the paragraphs extracted from a .docx file.
Each paragraph has its text, formatting, and our current
section type guess.

Classify each paragraph into one of these types:
{', '.join(SECTION_TYPES)}

Paragraphs:
{json.dumps(para_summary, indent=2)}

Return ONLY a JSON array with this structure:
[
  {{"index": 0, "section_type": "name"}},
  {{"index": 1, "section_type": "contact"}},
  ...
]
Include only paragraphs where you want to CHANGE the
current_guess. Skip paragraphs where the guess is correct.
Return empty array [] if all guesses are correct."""

        try:
            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=1000,
                temperature=0.1,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            raw = response.choices[0].message.content
            corrections = json.loads(raw)

            # Handle both array and object responses
            if isinstance(corrections, dict):
                corrections = corrections.get(
                    "corrections",
                    corrections.get("items", [])
                )

            # Apply AI corrections
            correction_map = {
                c["index"]: c["section_type"]
                for c in corrections
                if isinstance(c, dict)
                and "index" in c
                and "section_type" in c
                and c["section_type"] in SECTION_TYPES
            }

            for section in template_map.sections:
                if section.paragraph_index in correction_map:
                    section.section_type = correction_map[
                        section.paragraph_index
                    ]

            # Recalculate confidence
            detected = list({
                s.section_type for s in template_map.sections
                if s.section_type not in ("unknown", "section_header")
            })
            template_map.detected_sections = detected
            expected = {"name", "contact", "education",
                        "skills", "experience"}
            found = expected.intersection(set(detected))
            template_map.confidence = len(found) / len(expected)

            logger.info(
                f"AI mapping improved confidence to "
                f"{template_map.confidence:.2f}"
            )

        except Exception as e:
            logger.warning(f"AI mapping failed, using rules: {e}")

        return template_map
