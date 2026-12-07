"""
admin.py — Pydantic schemas for administrator inspection, analytics, and audit logs.
"""

from typing import Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field
from app.schemas.student import (
    StudentProfileResponse,
    AcademicRecordResponse,
    StudentSkillResponse,
    ProjectResponse,
    InternshipResponse,
    ActivityResponse,
    PredictionHistoryResponse,
)


class StudentListItemResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    roll_number: Optional[str] = None
    department: Optional[str] = None
    batch: Optional[str] = None
    cgpa: Optional[float] = None
    backlogs: int = 0
    placement_status: str
    internships_count: int = 0
    work_experience: bool = False
    company: Optional[str] = None
    package_lpa: Optional[float] = None
    created_at: Optional[datetime] = None
    profile_completion_status: str = "In Progress"
    latest_prediction_probability: Optional[float] = None
    latest_predicted_outcome: Optional[str] = None
    latest_prediction_date: Optional[datetime] = None
    model_version: Optional[str] = None


class PaginatedStudentListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[StudentListItemResponse]


class VerifiedPlacementOutcomeResponse(BaseModel):
    id: int
    company: str
    package_lpa: float
    role_title: Optional[str] = None
    offer_date: Optional[str] = None
    status: str

    model_config = {"from_attributes": True}


class VerifiedPlacementOutcomeCreate(BaseModel):
    company: str
    package_lpa: float = Field(..., ge=0.5, le=100.0)
    role_title: Optional[str] = "Associate Software Engineer"
    offer_date: Optional[str] = None
    status: str = "Verified"


class StudentDetailResponse(BaseModel):
    profile: StudentProfileResponse
    academics: Optional[AcademicRecordResponse] = None
    skills: list[StudentSkillResponse] = []
    projects: list[ProjectResponse] = []
    internships: list[InternshipResponse] = []
    activities: list[ActivityResponse] = []
    predictions: list[PredictionHistoryResponse] = []
    latest_prediction: Optional[PredictionHistoryResponse] = None
    placement_outcome: Optional[VerifiedPlacementOutcomeResponse] = None


class DepartmentStat(BaseModel):
    department: str
    total: int
    placed: int
    predicted_eligible: int


class BatchStat(BaseModel):
    year: str
    placed: int
    total: int
    rate: float


class PlacementAnalyticsResponse(BaseModel):
    total_registered: int
    total_students: Optional[int] = None
    eligible_candidates: int
    actual_placed: int
    placed_count: Optional[int] = None
    not_placed_count: Optional[int] = 0
    total_predictions: Optional[int] = 0
    placement_rate: float
    placement_rate_percent: Optional[float] = None
    students_with_predictions: Optional[int] = 0
    average_package_lpa: float
    department_stats: list[DepartmentStat] = []
    batch_stats: list[BatchStat] = []


class ModelMetricResponse(BaseModel):
    id: int
    model_name: str
    version: str
    algorithm: str
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    roc_auc: Optional[float] = None
    brier_score: Optional[float] = None
    decision_threshold: Optional[float] = 0.5
    data_source: Optional[str] = "REAL"
    dataset_rows: Optional[int] = None
    train_metrics_json: Optional[str] = None
    val_metrics_json: Optional[str] = None
    test_metrics_json: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    action: str
    target_type: Optional[str] = None
    target_id: Optional[str] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
