from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from app.database import Base
from datetime import datetime

class DatasetMeta(Base):
    __tablename__ = "dataset_meta"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    row_count = Column(Integer, nullable=False, default=0)
    column_count = Column(Integer, nullable=False, default=0)
    fingerprint = Column(String(64), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
