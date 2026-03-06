from sqlalchemy import Column, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid
from app.db.database import Base


class TrainingDocument(Base):
    __tablename__ = "training_documents"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    classification_id = Column(String, ForeignKey("classifications.id", ondelete="SET NULL"), nullable=True)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    raw_text = Column(Text, nullable=False)
    embedding = Column(Vector(1536), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    classification = relationship("Classification", back_populates="training_documents")
