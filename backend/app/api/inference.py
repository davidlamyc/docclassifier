from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.db.database import get_db
from app.models.result import InferenceResult
from app.schemas.document import InferenceResultOut
from app.services.pdf_service import extract_text_from_pdf, save_upload
from app.services.embedding_service import get_embedding
from app.services.classification_service import classify_and_extract
from app.core.config import settings

router = APIRouter(prefix="/inference", tags=["inference"])


@router.post("/classify", response_model=InferenceResultOut)
async def classify_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_bytes = await file.read()
    file_path = save_upload(file_bytes, file.filename, settings.FILE_STORAGE_PATH)

    raw_text = extract_text_from_pdf(file_path)
    if not raw_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    embedding = await get_embedding(raw_text)

    classification_result = await classify_and_extract(db, raw_text, embedding)

    result = InferenceResult(
        filename=file.filename,
        file_path=file_path,
        raw_text=raw_text,
        predicted_classification=classification_result["predicted_classification"],
        confidence_reasoning=classification_result["confidence_reasoning"],
        extracted_fields=classification_result["extracted_fields"]
    )
    db.add(result)
    await db.commit()
    await db.refresh(result)

    return result


@router.get("/results", response_model=List[InferenceResultOut])
async def list_results(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(InferenceResult).order_by(InferenceResult.created_at.desc())
    )
    return result.scalars().all()


@router.get("/results/{result_id}", response_model=InferenceResultOut)
async def get_result(result_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(InferenceResult).where(InferenceResult.id == result_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Result not found")
    return item
