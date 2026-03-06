from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.db.database import get_db
from app.models.document import TrainingDocument
from app.models.classification import Classification
from app.schemas.document import TrainingDocumentOut
from app.services.pdf_service import extract_text_from_pdf, save_upload
from app.services.embedding_service import get_embedding
from app.core.config import settings

router = APIRouter(prefix="/training", tags=["training"])


@router.post("/ingest", response_model=List[TrainingDocumentOut])
async def ingest_documents(
    classification_id: str = Form(...),
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db)
):
    # Validate classification exists
    result = await db.execute(select(Classification).where(Classification.id == classification_id))
    cls = result.scalar_one_or_none()
    if not cls:
        raise HTTPException(status_code=404, detail="Classification not found")

    ingested = []
    for upload in files:
        if not upload.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"{upload.filename} is not a PDF")

        file_bytes = await upload.read()
        file_path = save_upload(file_bytes, upload.filename, settings.FILE_STORAGE_PATH)

        raw_text = extract_text_from_pdf(file_path)
        if not raw_text.strip():
            raise HTTPException(status_code=400, detail=f"Could not extract text from {upload.filename}")

        embedding = await get_embedding(raw_text)

        doc = TrainingDocument(
            classification_id=classification_id,
            filename=upload.filename,
            file_path=file_path,
            raw_text=raw_text,
            embedding=embedding
        )
        db.add(doc)
        ingested.append(doc)

    await db.commit()
    for doc in ingested:
        await db.refresh(doc)

    return ingested


@router.get("/documents", response_model=List[TrainingDocumentOut])
async def list_training_documents(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TrainingDocument).order_by(TrainingDocument.created_at.desc()))
    return result.scalars().all()


@router.delete("/documents/{doc_id}")
async def delete_training_document(doc_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TrainingDocument).where(TrainingDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    await db.delete(doc)
    await db.commit()
    return {"deleted": True}
