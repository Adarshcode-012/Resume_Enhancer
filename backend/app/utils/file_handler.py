"""File upload validation and temp-file management.

All uploaded files are stored on disk using UUID-based filenames to prevent
path traversal. The original filename is NEVER used as the storage path.
"""

import logging
import os
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.config import get_settings

logger = logging.getLogger("polishcv.file_handler")


def _extension_from_filename(filename: str) -> str:
    """Extract and validate file extension."""
    return Path(filename).suffix.lower()


async def validate_file(file: UploadFile, max_size_bytes: int) -> tuple[bytes, str]:
    """Validate an uploaded file — extension, size, and MIME type.

    Returns:
        Tuple of (file contents as bytes, validated extension like '.pdf')

    Raises:
        HTTPException(400) on any validation failure.
    """
    if file.filename is None:
        raise HTTPException(status_code=400, detail="Filename is required.")

    ext = _extension_from_filename(file.filename)
    if ext not in {".pdf", ".docx"}:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Only PDF and DOCX are accepted.",
        )

    # Read contents and check size
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(contents) > max_size_bytes:
        max_mb = max_size_bytes / (1024 * 1024)
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {max_mb:.0f} MB.",
        )

    # MIME type check using file magic bytes (not entire file)
    # For PDF: check first 4 bytes == b'%PDF'
    # For DOCX: check first 2 bytes == b'PK' (ZIP format)
    if ext == ".pdf":
        if not contents.startswith(b'%PDF'):
            logger.warning(
                "PDF MIME check failed: file doesn't start with %%PDF signature",
            )
            raise HTTPException(
                status_code=400,
                detail="File content does not match PDF format.",
            )
    elif ext == ".docx":
        if not contents.startswith(b'PK'):
            logger.warning(
                "DOCX MIME check failed: file doesn't start with PK (ZIP) signature",
            )
            raise HTTPException(
                status_code=400,
                detail="File content does not match DOCX format.",
            )

    return contents, ext


def save_temp_file(contents: bytes, extension: str) -> str:
    """Save file contents to the temp directory with a UUID filename.

    Args:
        contents: Raw file bytes.
        extension: File extension including dot (e.g., '.pdf').

    Returns:
        The generated file_id (UUID string, without extension).
        
    Raises:
        HTTPException(503) if temp directory has too many files (overflow protection).
    """
    # Check temp directory size to prevent disk exhaustion
    settings = get_settings()
    temp_dir = settings.temp_path
    temp_files = os.listdir(temp_dir)
    non_keep = [f for f in temp_files if f != '.gitkeep']
    
    if len(non_keep) > 100:
        logger.warning(f"Temp directory overflow: {len(non_keep)} files exceed limit of 100")
        raise HTTPException(
            status_code=503,
            detail="Server is busy. Please try again shortly.",
        )
    
    file_id = uuid.uuid4().hex
    path = get_temp_path(file_id, extension)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contents)
    logger.info("Saved temp file: %s", file_id)
    return file_id


def get_temp_path(file_id: str, extension: str) -> Path:
    """Return the safe filesystem path for a temp file.

    The path is always inside TEMP_DIR — no user input is included in directory
    components, only the sanitized UUID file_id and validated extension.
    """
    settings = get_settings()
    # Validate file_id is a proper hex UUID to prevent traversal
    try:
        uuid.UUID(file_id, version=4)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid file identifier.")

    # Ensure extension is one of the allowed ones
    if extension not in {".pdf", ".docx"}:
        raise HTTPException(status_code=400, detail="Invalid file type.")

    return settings.temp_path / f"{file_id}{extension}"


def delete_temp_file(file_id: str, extension: str) -> None:
    """Delete a temporary file by its file_id. Silent if file doesn't exist."""
    try:
        path = get_temp_path(file_id, extension)
        if path.is_file():
            path.unlink()
            logger.info("Deleted temp file: %s", file_id)
    except Exception as exc:
        logger.warning("Failed to delete temp file %s: %s", file_id, exc)
