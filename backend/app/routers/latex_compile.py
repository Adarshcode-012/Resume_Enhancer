"""LaTeX compilation router — compiles LaTeX to PDF using pdflatex."""

import base64
import logging
import os
import shutil
import subprocess
import tempfile
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

logger = logging.getLogger("polishcv.latex_compile")
router = APIRouter(prefix="/api", tags=["latex-compile"])

PDFLATEX = shutil.which("pdflatex")


@router.get("/latex-compile-available")
async def check_compile_available():
    """Returns 200 if pdflatex is available, 503 otherwise."""
    if PDFLATEX:
        return {"available": True, "path": PDFLATEX}
    raise HTTPException(
        status_code=503,
        detail="pdflatex not found on this server."
    )


class CompileRequest(BaseModel):
    latex: str


class CompileResponse(BaseModel):
    pdf_base64: str


@router.post("/compile-latex", response_model=CompileResponse)
async def compile_latex(request: CompileRequest) -> CompileResponse:
    """
    Compile LaTeX source to PDF using pdflatex.
    Returns the PDF as a base64 string.
    """
    if not PDFLATEX:
        raise HTTPException(
            status_code=503,
            detail=(
                "pdflatex is not installed on this server. "
                "Please install MiKTeX (Windows) or TeX Live "
                "(Linux/macOS) and restart the backend."
            )
        )

    latex_source = request.latex.strip()
    if not latex_source:
        raise HTTPException(
            status_code=400,
            detail="LaTeX source is empty."
        )

    # Validate it looks like a LaTeX document
    if "\\documentclass" not in latex_source:
        raise HTTPException(
            status_code=400,
            detail="LaTeX source must contain \\documentclass."
        )

    # Write to a temp directory and compile
    tmp_dir = tempfile.mkdtemp(prefix="polishcv_latex_")
    tex_file = os.path.join(tmp_dir, "resume.tex")
    pdf_file = os.path.join(tmp_dir, "resume.pdf")

    try:
        with open(tex_file, "w", encoding="utf-8") as f:
            f.write(latex_source)

        # Run pdflatex twice for proper cross-references
        for run in range(2):
            result = subprocess.run(
                [
                    PDFLATEX,
                    "-interaction=nonstopmode",
                    "-halt-on-error",
                    "-output-directory", tmp_dir,
                    tex_file,
                ],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=tmp_dir,
            )

            if result.returncode != 0 and run == 1:
                # Extract useful error from log
                log_file = os.path.join(tmp_dir, "resume.log")
                error_lines = []
                if os.path.exists(log_file):
                    with open(log_file, "r", encoding="utf-8",
                              errors="replace") as lf:
                        for line in lf:
                            if line.startswith("!"):
                                error_lines.append(line.rstrip())
                            if len(error_lines) >= 10:
                                break
                error_msg = (
                    "\n".join(error_lines)
                    if error_lines
                    else (result.stderr or "pdflatex failed")
                )
                raise HTTPException(
                    status_code=422,
                    detail=f"LaTeX compilation error:\n{error_msg}"
                )

        if not os.path.exists(pdf_file):
            raise HTTPException(
                status_code=500,
                detail="PDF file was not created."
            )

        with open(pdf_file, "rb") as f:
            pdf_bytes = f.read()

        pdf_b64 = base64.b64encode(pdf_bytes).decode("utf-8")
        logger.info(
            f"Compiled LaTeX to PDF ({len(pdf_bytes)} bytes)"
        )
        return CompileResponse(pdf_base64=pdf_b64)

    except HTTPException:
        raise
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="LaTeX compilation timed out (120s limit). Try simplifying the document or check for missing packages."
        )
    except Exception as e:
        logger.error(f"Compile error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Compilation failed: {str(e)}"
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
