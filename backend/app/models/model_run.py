from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from app.database import Base
from datetime import datetime

class ModelRun(Base):
    __tablename__ = "model_runs"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    version = Column(String(100), nullable=False, unique=True)
    accuracy = Column(Float, nullable=False, default=0.0)
    precision_score = Column(Float, nullable=False, default=0.0)
    recall = Column(Float, nullable=False, default=0.0)
    f1_score = Column(Float, nullable=False, default=0.0)
    roc_auc = Column(Float, nullable=False, default=0.0)
    training_date = Column(DateTime, default=datetime.utcnow)
    dataset_size = Column(Integer, nullable=False, default=0)
    feature_count = Column(Integer, nullable=False, default=0)
    status = Column(String(50), nullable=False, default="trained")
    is_production = Column(Boolean, default=False)
    confusion_matrix = Column(Text, nullable=True)
    roc_curve_data = Column(Text, nullable=True)
    feature_importance = Column(Text, nullable=True)
    cross_val_scores = Column(Text, nullable=True)
