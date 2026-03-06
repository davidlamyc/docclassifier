from pydantic import BaseModel
from typing import Optional, Any, Dict
from datetime import datetime


class TrainingDocumentOut(BaseModel):
    id: str
    classification_id: Optional[str]
    filename: str
    created_at: datetime
    class Config:
        from_attributes = True


class InferenceResultOut(BaseModel):
    id: str
    filename: str
    predicted_classification: Optional[str]
    confidence_reasoning: Optional[str]
    extracted_fields: Optional[Dict[str, Any]]
    created_at: datetime
    class Config:
        from_attributes = True
