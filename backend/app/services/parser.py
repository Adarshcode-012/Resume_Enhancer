"""Resume parser — extracts structured data from PDF and DOCX files.

Always calls delete_temp_file() after parsing, regardless of success or failure.
"""

import logging
import re

import pdfplumber
from docx import Document

from app.models.resume import (
    ContactInfo,
    EducationEntry,
    ExperienceEntry,
    ProjectEntry,
    ResumeData,
)
from app.utils.file_handler import delete_temp_file, get_temp_path

logger = logging.getLogger("polishcv.parser")

# ---------------------------------------------------------------------------
# Domain detection keywords
# ---------------------------------------------------------------------------
_DOMAIN_KEYWORDS: dict[str, set[str]] = {
    "engineering": {
        "python", "java", "javascript", "react", "node", "github", "algorithm",
        "data structures", "ml", "api", "c++", "sql", "docker", "kubernetes",
        "tensorflow", "aws", "backend", "frontend", "devops", "software",
        "engineer", "developer", "programming", "git", "linux", "database",
        "machine learning", "deep learning", "artificial intelligence",
    },
    "business": {
        "mba", "finance", "marketing", "sales", "consulting", "excel",
        "market research", "business development", "revenue", "operations",
        "strategy", "management", "accounting", "economics", "roi",
        "stakeholder", "p&l", "supply chain", "logistics",
    },
    "design": {
        "figma", "adobe", "ui/ux", "illustrator", "prototype", "wireframe",
        "photoshop", "sketch", "user research", "interaction design",
        "visual design", "typography", "branding", "indesign",
    },
}


def detect_domain(text: str) -> str:
    """Auto-detect resume domain from text. Returns 'general' as fallback."""
    if not text or not text.strip():
        return "general"

    lower = text.lower()
    scores: dict[str, int] = {}

    for domain, keywords in _DOMAIN_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in lower)
        scores[domain] = score

    best = max(scores, key=scores.get)  # type: ignore[arg-type]
    if scores[best] >= 2:
        return best
    return "general"


# ---------------------------------------------------------------------------
# Text extraction
# ---------------------------------------------------------------------------

def _extract_pdf_text(file_path: str) -> str:
    """Extract text from PDF using multiple strategies.
    
    Strategy 1: pdfminer.six (best for text PDFs)
    Strategy 2: pypdf (fallback)
    Strategy 3: pdfplumber (legacy fallback)
    
    Returns the best non-empty result.
    """
    text = ""

    # Strategy 1: pdfminer.six
    try:
        import io
        from pdfminer.high_level import extract_text as pdfminer_extract
        from pdfminer.layout import LAParams

        laparams = LAParams(
            line_margin=0.5,
            word_margin=0.1,
            char_margin=2.0,
            all_texts=True,
        )
        with open(file_path, "rb") as f:
            text = pdfminer_extract(f, laparams=laparams)
            if text and len(text.strip()) > 100:
                logger.info("PDF extraction successful with pdfminer.six")
                return text.strip()
    except Exception as e:
        logger.warning(f"pdfminer extraction failed: {e}")

    # Strategy 2: pypdf
    try:
        import io
        import pypdf
        reader = pypdf.PdfReader(file_path)
        pages = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            pages.append(page_text)
        text = "\n".join(pages)
        if text and len(text.strip()) > 50:
            logger.info("PDF extraction successful with pypdf")
            return text.strip()
    except Exception as e:
        logger.warning(f"pypdf extraction failed: {e}")

    # Strategy 3: pdfplumber (legacy fallback)
    try:
        parts: list[str] = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    parts.append(page_text)
        text = "\n\n".join(parts)
        if text and len(text.strip()) > 50:
            logger.info("PDF extraction successful with pdfplumber")
            return text.strip()
    except Exception as e:
        logger.warning(f"pdfplumber extraction failed: {e}")

    logger.warning(f"All PDF extraction strategies failed; returning empty or partial text")
    return text.strip() if text else ""


def _extract_docx_text(file_path: str) -> str:
    """Extract text from a DOCX file."""
    doc = Document(file_path)
    paragraphs: list[str] = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            paragraphs.append(text)
    # Also extract table content
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                paragraphs.append(" | ".join(cells))
    return "\n".join(paragraphs)


# ---------------------------------------------------------------------------
# Structured field extraction (regex-based heuristics)
# ---------------------------------------------------------------------------

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(r"[\+]?[\d\s\-().]{7,15}")
_LINKEDIN_RE = re.compile(r"linkedin\.com/in/[\w\-]+", re.IGNORECASE)
_GITHUB_RE = re.compile(r"github\.com/[\w\-]+", re.IGNORECASE)
_URL_RE = re.compile(r"https?://[^\s]+")

# Section heading patterns
_SECTION_PATTERNS: dict[str, re.Pattern[str]] = {
    "objective": re.compile(
        r"^(?:career\s*)?(?:objective|summary|profile|about\s*me)\s*:?\s*$",
        re.IGNORECASE,
    ),
    "education": re.compile(
        r"^education(?:al\s*background)?\s*:?\s*$", re.IGNORECASE
    ),
    "skills": re.compile(
        r"^(?:technical\s*)?(?:skills|competencies|technologies)\s*:?\s*$",
        re.IGNORECASE,
    ),
    "experience": re.compile(
        r"^(?:work\s*)?(?:experience|employment|work\s*history)\s*:?\s*$",
        re.IGNORECASE,
    ),
    "projects": re.compile(
        r"^(?:academic\s*|personal\s*)?projects?\s*:?\s*$", re.IGNORECASE
    ),
    "certifications": re.compile(
        r"^(?:certifications?|licenses?|courses?)\s*:?\s*$", re.IGNORECASE
    ),
    "achievements": re.compile(
        r"^(?:achievements?|awards?|honors?|accomplishments?)\s*:?\s*$",
        re.IGNORECASE,
    ),
}

_YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")
_CGPA_RE = re.compile(r"(?:cgpa|gpa|percentage|%)\s*[:\-]?\s*([\d.]+)", re.IGNORECASE)
_DEGREE_KEYWORDS = {
    "b.tech", "btech", "b.e", "b.sc", "bsc", "b.a", "ba", "m.tech", "mtech",
    "m.sc", "msc", "m.a", "ma", "mba", "ph.d", "phd", "diploma", "bachelor",
    "master", "associate", "b.com", "bcom", "m.com",
}


def _split_sections(text: str) -> dict[str, str]:
    """Split raw text into sections by detecting headings."""
    sections: dict[str, str] = {}
    current_section = "header"
    current_lines: list[str] = []

    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            current_lines.append("")
            continue

        matched = False
        for section_name, pattern in _SECTION_PATTERNS.items():
            if pattern.match(stripped):
                # Save previous section
                sections[current_section] = "\n".join(current_lines).strip()
                current_section = section_name
                current_lines = []
                matched = True
                break

        # Also match ALL-CAPS headings
        if (
            not matched
            and stripped.upper() == stripped
            and len(stripped) > 2
            and len(stripped) < 50
            and stripped.replace(" ", "").isalpha()
        ):
            normalized = stripped.lower()
            for section_name, pattern in _SECTION_PATTERNS.items():
                if pattern.match(normalized):
                    sections[current_section] = "\n".join(current_lines).strip()
                    current_section = section_name
                    current_lines = []
                    matched = True
                    break

        if not matched:
            current_lines.append(line)

    sections[current_section] = "\n".join(current_lines).strip()
    return sections


def _extract_contact(header_text: str, full_text: str) -> ContactInfo:
    """Extract contact info from the header area and full text."""
    search_text = header_text if header_text else full_text[:500]

    email_match = _EMAIL_RE.search(search_text)
    phone_match = _PHONE_RE.search(search_text)
    linkedin_match = _LINKEDIN_RE.search(full_text)
    github_match = _GITHUB_RE.search(full_text)

    # Name: usually first non-empty line
    lines = [line.strip() for line in search_text.split("\n") if line.strip()]
    name = ""
    if lines:
        first_line = lines[0]
        # Name is likely the first line if it doesn't look like an email/phone/url
        if not _EMAIL_RE.search(first_line) and not _URL_RE.search(first_line):
            name = first_line

    # Extra URLs for portfolio
    portfolio = ""
    urls = _URL_RE.findall(full_text[:800])
    for url in urls:
        if "linkedin" not in url.lower() and "github" not in url.lower():
            portfolio = url
            break

    return ContactInfo(
        full_name=name,
        email=email_match.group() if email_match else "",
        phone=phone_match.group().strip() if phone_match else "",
        linkedin=linkedin_match.group() if linkedin_match else "",
        github=github_match.group() if github_match else "",
        portfolio=portfolio,
    )


def _extract_education(text: str) -> list[EducationEntry]:
    """Parse education entries from the education section text."""
    if not text.strip():
        return []

    entries: list[EducationEntry] = []
    # Split by double newlines or lines containing degree keywords
    blocks = re.split(r"\n\s*\n", text)

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        lines = [line.strip() for line in block.split("\n") if line.strip()]
        institution = ""
        degree = ""
        cgpa = ""
        year_range = ""

        for line in lines:
            lower = line.lower()
            # Check for degree keywords
            if any(kw in lower for kw in _DEGREE_KEYWORDS):
                degree = line
            # Check for CGPA/GPA
            cgpa_match = _CGPA_RE.search(line)
            if cgpa_match:
                cgpa = cgpa_match.group()
            # Check for years
            years = _YEAR_RE.findall(line)
            if len(years) >= 2:
                year_range = f"{years[0]}–{years[-1]}"
            elif len(years) == 1 and not year_range:
                year_range = years[0]

        # Institution: usually the first line that isn't degree
        for line in lines:
            if line != degree and not _CGPA_RE.search(line):
                institution = line
                break

        if institution or degree:
            entries.append(EducationEntry(
                institution=institution,
                degree=degree,
                cgpa_or_percentage=cgpa,
                year_range=year_range,
            ))

    return entries if entries else [EducationEntry()]


def _extract_skills(text: str) -> list[str]:
    """Parse skills from the skills section text."""
    if not text.strip():
        return []

    skills: list[str] = []
    # Try comma-separated, pipe-separated, or bullet-separated
    for line in text.split("\n"):
        line = line.strip().lstrip("•-*·▪")
        if not line:
            continue
        # Split by common delimiters
        parts = re.split(r"[,|;·•]", line)
        for part in parts:
            part = part.strip().lstrip("•-*·▪").strip()
            if part and len(part) < 60:
                skills.append(part)

    return skills


def _extract_projects(text: str) -> list[ProjectEntry]:
    """Parse project entries from the projects section text."""
    if not text.strip():
        return []

    entries: list[ProjectEntry] = []
    blocks = re.split(r"\n\s*\n", text)

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        lines = [line.strip() for line in block.split("\n") if line.strip()]
        title = lines[0] if lines else ""
        desc_lines = lines[1:] if len(lines) > 1 else []

        # Look for tech stack in parens or after "Tech:"
        tech = ""
        description_parts: list[str] = []
        for line in desc_lines:
            tech_match = re.search(
                r"(?:tech(?:nolog(?:y|ies))?|stack|tools?|built\s*with)\s*[:\-]\s*(.+)",
                line,
                re.IGNORECASE,
            )
            if tech_match:
                tech = tech_match.group(1).strip()
            else:
                description_parts.append(line.lstrip("•-*·▪ "))

        entries.append(ProjectEntry(
            title=title.lstrip("•-*·▪0123456789. "),
            description=" ".join(description_parts),
            tech_stack=tech,
        ))

    return entries


def _extract_experience(text: str) -> list[ExperienceEntry]:
    """Parse experience entries from the experience section text."""
    if not text.strip():
        return []

    entries: list[ExperienceEntry] = []
    blocks = re.split(r"\n\s*\n", text)

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        lines = [line.strip() for line in block.split("\n") if line.strip()]
        company = lines[0] if lines else ""
        role = ""
        duration = ""
        desc_lines: list[str] = []

        for line in lines[1:]:
            years = _YEAR_RE.findall(line)
            if years and not duration:
                duration = line
            elif not role and not line.startswith(("•", "-", "*")):
                role = line
            else:
                desc_lines.append(line.lstrip("•-*·▪ "))

        entries.append(ExperienceEntry(
            company=company.lstrip("•-*·▪0123456789. "),
            role=role,
            duration=duration,
            description=" ".join(desc_lines),
        ))

    return entries


def _extract_list_items(text: str) -> list[str]:
    """Extract bullet/line items from a section."""
    if not text.strip():
        return []
    items: list[str] = []
    for line in text.split("\n"):
        line = line.strip().lstrip("•-*·▪0123456789. ")
        if line and len(line) > 3:
            items.append(line)
    return items


def _find_missing_sections(data: ResumeData) -> list[str]:
    """Identify sections that are empty or missing."""
    missing: list[str] = []
    if not data.contact.full_name:
        missing.append("Full Name")
    if not data.contact.email:
        missing.append("Email")
    if not data.objective:
        missing.append("Career Objective")
    if not data.education:
        missing.append("Education")
    if not data.skills:
        missing.append("Skills")
    if not data.experience:
        missing.append("Work Experience")
    if not data.projects:
        missing.append("Projects")
    return missing


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

class ResumeParser:
    """Parses uploaded resume files into structured ResumeData."""

    async def parse(self, file_id: str, file_type: str) -> ResumeData:
        """Extract structured data from an uploaded resume.

        Always deletes the temp file afterward (try/finally).
        """
        extension = f".{file_type}"
        try:
            path = get_temp_path(file_id, extension)

            if file_type == "pdf":
                raw_text = _extract_pdf_text(str(path))
            elif file_type == "docx":
                raw_text = _extract_docx_text(str(path))
            else:
                raise ValueError(f"Unsupported file type: {file_type}")

            if not raw_text.strip():
                raise ValueError("Could not extract any text from the file.")

            # Split into sections
            sections = _split_sections(raw_text)

            # Extract structured data
            contact = _extract_contact(
                sections.get("header", ""), raw_text
            )
            objective = sections.get("objective", "").strip()
            education = _extract_education(sections.get("education", ""))
            skills = _extract_skills(sections.get("skills", ""))
            projects = _extract_projects(sections.get("projects", ""))
            experience = _extract_experience(sections.get("experience", ""))
            certifications = _extract_list_items(
                sections.get("certifications", "")
            )
            achievements = _extract_list_items(
                sections.get("achievements", "")
            )
            domain = detect_domain(raw_text)

            data = ResumeData(
                contact=contact,
                objective=objective,
                education=education,
                skills=skills,
                projects=projects,
                experience=experience,
                certifications=certifications,
                achievements=achievements,
                raw_text=raw_text,
                domain=domain,
            )

            data.missing_sections = _find_missing_sections(data)
            return data

        finally:
            delete_temp_file(file_id, extension)
