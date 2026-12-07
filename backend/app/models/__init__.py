"""Database Models Package."""
from app.models.user import User
from app.models.revoked_token import RevokedToken
from app.models.student_profile import StudentProfile
from app.models.academic_record import AcademicRecord
from app.models.skill import Skill, StudentSkill
from app.models.project import Project
from app.models.internship import Internship
from app.models.certification import Certification
from app.models.activity import ExtracurricularActivity
from app.models.model_version import ModelVersion
from app.models.prediction import Prediction
from app.models.placement_outcome import VerifiedPlacementOutcome, PlacementOutcome
from app.models.audit_log import AuditLog
from app.models.model_run import ModelRun
from app.models.dataset_meta import DatasetMeta

from app.models import (
    user,
    student_profile,
    academic_record,
    skill,
    project,
    internship,
    certification,
    activity,
    prediction,
    model_version,
    audit_log,
    placement_outcome,
    revoked_token,
    model_run,
    dataset_meta,
)

__all__ = [
    "User",
    "RevokedToken",
    "StudentProfile",
    "AcademicRecord",
    "Skill",
    "StudentSkill",
    "Project",
    "Internship",
    "Certification",
    "ExtracurricularActivity",
    "ModelVersion",
    "Prediction",
    "VerifiedPlacementOutcome",
    "PlacementOutcome",
    "AuditLog",
    "ModelRun",
    "DatasetMeta",
]
