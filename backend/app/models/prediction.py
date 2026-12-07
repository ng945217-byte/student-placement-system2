from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Prediction(Base):
    """
    Placement prediction trial records and audit logs.
    """
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_profile_id = Column(
        Integer,
        ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    user_id = Column(Integer, nullable=True, index=True)
    model_version_id = Column(
        Integer,
        ForeignKey("model_versions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    input_features = Column(Text, nullable=True)
    input_features_json = Column(Text, nullable=True)  # Legacy compatibility column
    predicted_outcome = Column(String(50), nullable=False)  # 'Placed', 'Not Placed', 'Eligible'
    placement_probability = Column(Float, nullable=True)  # 0.0 - 1.0 probability
    shap_explanation = Column(Text, nullable=True)  # JSON serialized SHAP factors
    shap_values_json = Column(Text, nullable=True)  # Legacy compatibility column
    recommendations_json = Column(Text, nullable=True)  # Legacy compatibility column

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    student_profile = relationship("StudentProfile", back_populates="predictions")
    model_version = relationship("ModelVersion", back_populates="predictions")

    def __init__(self, **kwargs):
        if "input_features_json" in kwargs and "input_features" not in kwargs:
            kwargs["input_features"] = kwargs["input_features_json"]
        elif "input_features" in kwargs and "input_features_json" not in kwargs:
            kwargs["input_features_json"] = kwargs["input_features"]
        if "shap_values_json" in kwargs and "shap_explanation" not in kwargs:
            kwargs["shap_explanation"] = kwargs["shap_values_json"]
        elif "shap_explanation" in kwargs and "shap_values_json" not in kwargs:
            kwargs["shap_values_json"] = kwargs["shap_explanation"]
        super().__init__(**kwargs)
