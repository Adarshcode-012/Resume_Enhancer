"""LinkedIn profile review router — POST /api/linkedin/review"""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from app.routers.auth import get_current_user
from app.services.linkedin_reviewer import review_linkedin_pdf
from app.utils.usage import check_and_increment, record_tokens

router = APIRouter(prefix="/api/linkedin", tags=["linkedin"])

_MAX_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/review")
async def review_profile(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
) -> JSONResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    pdf_bytes = await file.read()
    if len(pdf_bytes) > _MAX_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Max 10 MB.")

    await check_and_increment(user, "linkedin")

    try:
        result = review_linkedin_pdf(pdf_bytes)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Review failed: {str(e)}")

    tu = result.get("token_usage", {})
    await record_tokens(
        user, "linkedin",
        tu.get("input_tokens", 0),
        tu.get("output_tokens", 0),
        tu.get("cost_usd", 0.0),
    )

    return JSONResponse(content=result)
