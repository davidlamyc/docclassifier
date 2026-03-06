from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.db.database import get_db
from app.models.classification import Classification, FieldSchema
from app.schemas.classification import ClassificationCreate, ClassificationOut, ClassificationUpdate

router = APIRouter(prefix="/classifications", tags=["classifications"])


@router.get("/", response_model=list[ClassificationOut])
async def list_classifications(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Classification))
    items = result.scalars().all()
    # Eagerly load field_schemas
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(Classification).options(selectinload(Classification.field_schemas))
    )
    return result.scalars().all()


@router.post("/", response_model=ClassificationOut)
async def create_classification(payload: ClassificationCreate, db: AsyncSession = Depends(get_db)):
    cls = Classification(
        name=payload.name,
        description=payload.description,
        keywords=payload.keywords
    )
    db.add(cls)
    await db.flush()

    for fs in payload.field_schemas:
        field = FieldSchema(
            classification_id=cls.id,
            field_name=fs.field_name,
            field_type=fs.field_type,
            description=fs.description,
            required=fs.required
        )
        db.add(field)

    await db.commit()
    await db.refresh(cls)

    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(Classification)
        .options(selectinload(Classification.field_schemas))
        .where(Classification.id == cls.id)
    )
    return result.scalar_one()


@router.get("/{cls_id}", response_model=ClassificationOut)
async def get_classification(cls_id: str, db: AsyncSession = Depends(get_db)):
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(Classification)
        .options(selectinload(Classification.field_schemas))
        .where(Classification.id == cls_id)
    )
    cls = result.scalar_one_or_none()
    if not cls:
        raise HTTPException(status_code=404, detail="Classification not found")
    return cls


@router.put("/{cls_id}", response_model=ClassificationOut)
async def update_classification(cls_id: str, payload: ClassificationUpdate, db: AsyncSession = Depends(get_db)):
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(Classification)
        .options(selectinload(Classification.field_schemas))
        .where(Classification.id == cls_id)
    )
    cls = result.scalar_one_or_none()
    if not cls:
        raise HTTPException(status_code=404, detail="Classification not found")

    if payload.name is not None:
        cls.name = payload.name
    if payload.description is not None:
        cls.description = payload.description
    if payload.keywords is not None:
        cls.keywords = payload.keywords

    await db.commit()
    await db.refresh(cls)
    return cls


@router.delete("/{cls_id}")
async def delete_classification(cls_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Classification).where(Classification.id == cls_id))
    cls = result.scalar_one_or_none()
    if not cls:
        raise HTTPException(status_code=404, detail="Classification not found")
    await db.delete(cls)
    await db.commit()
    return {"deleted": True}
