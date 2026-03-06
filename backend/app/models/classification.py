from sqlalchemy import Column, String, Text, ARRAY, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.db.database import Base


class Classification(Base):
    __tablename__ = "classifications"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    keywords = Column(ARRAY(String), nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    field_schemas = relationship("FieldSchema", back_populates="classification", cascade="all, delete-orphan")
    training_documents = relationship("TrainingDocument", back_populates="classification")


class FieldSchema(Base):
    __tablename__ = "field_schemas"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    classification_id = Column(String, ForeignKey("classifications.id", ondelete="CASCADE"), nullable=False)
    field_name = Column(String(255), nullable=False)
    field_type = Column(String(50), nullable=False, default="string")  # string, number, date
    description = Column(Text, nullable=True)
    required = Column(Integer, default=1)

    classification = relationship("Classification", back_populates="field_schemas")
