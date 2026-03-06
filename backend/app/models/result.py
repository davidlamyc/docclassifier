from sqlalchemy import Column, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.sql import func
import uuid
from app.db.database import Base


class InferenceResult(Base):
    __tablename__ = "inference_results"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    predicted_classification = Column(String(255), nullable=True)
    confidence_reasoning = Column(Text, nullable=True)
    extracted_fields = Column(JSON, nullable=True)
    raw_text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
