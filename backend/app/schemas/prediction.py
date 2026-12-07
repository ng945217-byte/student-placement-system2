"""
prediction.py — Pydantic schemas for prediction requests and responses.
"""
from pydantic import BaseModel, Field, model_validator
from typing import Optional, Any
from datetime import datetime


class PredictionRequest(BaseModel):
    """
    Input features for one student's placement prediction.
    Features align with the trained historical dataset schema.
    Optional fields allow fallback to student profile data if omitted.
    """
    gender:         str   = Field(..., pattern="^(M|F)$", description="Gender ('M' or 'F')")
    ssc_p:          float = Field(..., ge=0.0, le=100.0, description="10th percentage (0-100)")
    ssc_b:          str   = Field("Central", description="Central or Others")
    hsc_p:          float = Field(..., ge=0.0, le=100.0, description="12th percentage (0-100)")
    hsc_b:          str   = Field("Central", description="Central or Others")
    hsc_s:          str   = Field("Commerce", description="Commerce / Science / Arts")
    degree_p:       float = Field(..., ge=0.0, le=100.0, description="Degree percentage (0-100)")
    degree_t:       str   = Field("Sci&Tech", description="Sci&Tech / Comm&Mgmt / Others")
    workex:         str   = Field(..., pattern="^(Yes|No)$", description="Work experience ('Yes' or 'No')")
    etest_p:        float = Field(..., ge=0.0, le=100.0, description="Employability / Aptitude test % (0-100)")
    specialisation: str   = Field("Mkt&Fin", description="Mkt&Fin or Mkt&HR")
    mba_p:          float = Field(..., ge=0.0, le=100.0, description="MBA / Communication percentage (0-100)")

    # Optional profile support fields
    cgpa:              Optional[float] = None
    active_backlogs:    Optional[int] = None
    internships_count:  Optional[int] = None
    work_experience:    Optional[bool] = None
    projects_count:     Optional[int] = None
    skills_count:       Optional[int] = None
    communication_score: Optional[float] = None


class FeaturePerformanceScore(BaseModel):
    """
    Normalized 0-100 benchmark performance score for an academic or profile feature.
    Completely separate from model probability and raw SHAP contributions.
    """
    feature:      str
    label:        str
    raw_value:    Optional[Any] = None
    raw_display:  str
    score:        Optional[float] = None
    status:       str  # 'Strong' | 'Moderate' | 'Needs Improvement' | 'Categorical' | 'Unavailable'
    color:        str  # 'green' | 'amber' | 'red' | 'gray'
    is_scorable:  bool = True
    explanation:  str


class ShapContribution(BaseModel):
    """One feature's SHAP contribution to the prediction."""
    feature:       str
    label:         Optional[str] = None
    value:         Optional[Any] = None
    contribution:  float
    direction:     Optional[str] = None     # 'positive' (pushes towards Placed) | 'negative' (pushes towards Not Placed)
    feature_score: Optional[float] = None  # Normalized performance score when available
    explanation:   Optional[str] = None     # Context on whether it aids or hinders placement odds

    @model_validator(mode="after")
    def populate_label(self):
        if not self.label:
            self.label = self.feature
        if self.direction is None:
            self.direction = "positive" if self.contribution >= 0 else "negative"
        return self


class Recommendation(BaseModel):
    """One personalised recommendation for the student."""
    feature:    Optional[str] = None
    title:      str = ""
    area:       str = ""
    suggestion: str = ""
    message:    str = ""
    priority:   str = "medium"   # 'high', 'medium', or 'low'

    @model_validator(mode="after")
    def sync_synonyms(self):
        if not self.title and self.area:
            self.title = self.area
        elif not self.area and self.title:
            self.area = self.title
        if not self.suggestion and self.message:
            self.suggestion = self.message
        elif not self.message and self.suggestion:
            self.message = self.suggestion
        return self


class PredictionResponse(BaseModel):
    """Full response contract for a prediction request."""
    id:                    int
    prediction_id:         Optional[int] = None
    model_version:         str = "unknown"
    model_name:            str = "Classifier"
    predicted_outcome:     str           # 'Placed' or 'Not Placed'
    predicted_class:       Optional[str] = None
    placement_probability: Optional[float] = None
    estimated_probability: Optional[float] = None
    decision_threshold:    float = 0.50
    explanation_status:    str = "available"  # 'available' or 'unavailable'
    shap_contributions:    list[ShapContribution] = []
    feature_scores:        list[FeaturePerformanceScore] = []
    recommendations:       list[Recommendation]   = []
    created_at:            datetime

    @model_validator(mode="after")
    def sync_aliases(self):
        if self.prediction_id is None:
            self.prediction_id = self.id
        if self.predicted_class is None:
            self.predicted_class = self.predicted_outcome
        if self.estimated_probability is None:
            self.estimated_probability = self.placement_probability
        elif self.placement_probability is None:
            self.placement_probability = self.estimated_probability
        return self

    model_config = {"from_attributes": True}


class PredictionHistoryItem(BaseModel):
    """Compact prediction record for history listing."""
    id:                    int
    prediction_id:         Optional[int] = None
    predicted_outcome:     str
    predicted_class:       Optional[str] = None
    placement_probability: Optional[float] = None
    estimated_probability: Optional[float] = None
    decision_threshold:    Optional[float] = 0.50
    model_version:         Optional[str] = None
    created_at:            datetime

    @model_validator(mode="after")
    def sync_aliases(self):
        if self.prediction_id is None:
            self.prediction_id = self.id
        if self.predicted_class is None:
            self.predicted_class = self.predicted_outcome
        if self.estimated_probability is None:
            self.estimated_probability = self.placement_probability
        elif self.placement_probability is None:
            self.placement_probability = self.estimated_probability
        return self

    model_config = {"from_attributes": True}


class AdminPredictionListItem(BaseModel):
    """Prediction audit log row for admin monitoring."""
    id:                    int
    student_id:            Optional[int] = None
    student_name:          str
    roll_number:           str
    department:            str
    predicted_outcome:     str
    placement_probability: Optional[float] = None
    actual_outcome:        Optional[str] = "Unknown"
    model_version:         Optional[str] = None
    created_at:            datetime

    model_config = {"from_attributes": True}
