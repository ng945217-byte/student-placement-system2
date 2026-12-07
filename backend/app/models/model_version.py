from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class ModelVersion(Base):
    """
    Catalog of trained machine learning model runs and production versions.
    Tracks training, validation, and held-out test metrics, threshold calibration,
    and synthetic vs real data provenance.
    """
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    model_name = Column(String(100), nullable=False)
    version = Column(String(100), unique=True, index=True, nullable=False)
    algorithm = Column(String(100), nullable=False)

    # Provenance
    data_source = Column(String(50), nullable=False, default="REAL")  # 'REAL' | 'SYNTHETIC'
    dataset_rows = Column(Integer, nullable=True)
    dataset_fingerprint = Column(String(64), nullable=True)  # SHA-256 hash

    # Final held-out test metrics
    accuracy = Column(Float, nullable=True)
    precision = Column(Float, nullable=True)
    recall = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
    roc_auc = Column(Float, nullable=True)
    brier_score = Column(Float, nullable=True)

    # Detailed metrics per split
    train_metrics_json = Column(Text, nullable=True)
    val_metrics_json = Column(Text, nullable=True)
    test_metrics_json = Column(Text, nullable=True)

    # Calibration & decision boundary
    decision_threshold = Column(Float, default=0.5, nullable=False)
    feature_names_json = Column(Text, nullable=True)

    is_active = Column(Boolean, default=False, nullable=False)
    artifact_path = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    predictions = relationship("Prediction", back_populates="model_version")
