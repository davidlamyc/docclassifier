from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class FieldSchemaCreate(BaseModel):
    field_name: str
    field_type: str = "string"
    description: Optional[str] = None
    required: int = 1


class FieldSchemaOut(FieldSchemaCreate):
    id: str
    classification_id: str
    class Config:
        from_attributes = True


class ClassificationCreate(BaseModel):
    name: str
    description: Optional[str] = None
    keywords: List[str] = []
    field_schemas: List[FieldSchemaCreate] = []


class ClassificationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[List[str]] = None


class ClassificationOut(BaseModel):
    id: str
    name: str
    description: Optional[str]
    keywords: List[str]
    field_schemas: List[FieldSchemaOut]
    created_at: datetime
    class Config:
        from_attributes = True
