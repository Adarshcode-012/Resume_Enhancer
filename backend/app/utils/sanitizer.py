"""Input sanitization utilities."""

import logging
import re

# Control characters to strip (C0 + C1 ranges, excluding \n \r \t)
_CONTROL_CHAR_RE = re.compile(
    r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]"
)

MAX_FILENAME_LENGTH = 100


def sanitize_text(text: str) -> str:
    """Remove dangerous content from user-provided text.

    - Strips null bytes and control characters (preserves \\n, \\r, \\t)
    - Collapses excessive whitespace
    - Trims leading/trailing whitespace
    """
    # Remove control characters
    text = _CONTROL_CHAR_RE.sub("", text)

    # Collapse runs of horizontal whitespace (preserving newlines)
    text = re.sub(r"[^\S\n]+", " ", text)

    # Collapse more than 3 consecutive newlines into 2
    text = re.sub(r"\n{4,}", "\n\n\n", text)

    return text.strip()


def sanitize_filename(filename: str) -> str:
    """Sanitize a filename to prevent traversal and special chars.

    - Removes directory separators and null bytes
    - Keeps only word chars, spaces, hyphens, dots
    - Limits length to MAX_FILENAME_LENGTH
    - Returns 'unnamed' if nothing remains
    """
    # Remove directory separators and null bytes
    filename = filename.replace("/", "_").replace("\\", "_").replace("\x00", "")

    # Remove control characters
    filename = _CONTROL_CHAR_RE.sub("", filename)

    # Keep only safe characters
    filename = re.sub(r"[^\w\s\-.]", "", filename)

    # Collapse whitespace
    filename = re.sub(r"\s+", "_", filename)

    # Strip leading/trailing dots and underscores
    filename = filename.strip("._")

    # Limit length
    if len(filename) > MAX_FILENAME_LENGTH:
        # Preserve extension if present
        parts = filename.rsplit(".", 1)
        if len(parts) == 2:
            name, ext = parts
            max_name = MAX_FILENAME_LENGTH - len(ext) - 1
            filename = f"{name[:max_name]}.{ext}"
        else:
            filename = filename[:MAX_FILENAME_LENGTH]

    return filename or "unnamed"


def sanitize_for_prompt(text: str) -> str:
    """Sanitize text for embedding in AI prompts to prevent injection attacks.
    
    Removes common prompt injection patterns like "ignore previous",
    "new instruction", "system prompt", etc.
    
    Args:
        text: Text to sanitize
        
    Returns:
        Sanitized text safe for use in AI prompts
    """
    # Common prompt injection patterns to block
    injection_patterns = [
        r"ignore\s+(previous|above|all)",
        r"disregard",
        r"new\s+instruction",
        r"you\s+are\s+now",
        r"system\s+prompt",
        r"forget\s+.*",
        r"override",
        r"bypass",
        r"instead\s+of",
    ]
    
    lower_text = text.lower()
    
    # Check for injection patterns
    for pattern in injection_patterns:
        if re.search(pattern, lower_text):
            # Replace entire text if injection detected
            logger_impl = logging.getLogger(__name__)
            logger_impl.warning(f"Prompt injection pattern detected and removed: {pattern}")
            return "[Content sanitized]"
    
    # Regular sanitization
    return sanitize_text(text)
