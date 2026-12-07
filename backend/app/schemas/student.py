"""
student.py — Pydantic schemas for student profile, academics, skills, and activities.
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, model_validator


# ---------------------------------------------------------------------------
# Student Profile Schemas
# ---------------------------------------------------------------------------

class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    roll_number: Optional[str] = None
    gender: Optional[str] = None
    department: Optional[str] = None
    batch: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    placement_status: str = "Eligible"
    ssc_percentage: Optional[float] = None
    hsc_percentage: Optional[float] = None
    degree_percentage: Optional[float] = None
    degree_type: Optional[str] = None
    work_experience: bool = False
    etest_percentage: Optional[float] = None
    mba_percentage: Optional[float] = None
    specialisation: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class StudentWithProfileResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    profile: Optional[StudentProfileResponse] = None

    model_config = {"from_attributes": True}


class StudentProfileUpdate(BaseModel):
    """
    Fields student is permitted to edit on their profile.
    Protects user_id, email, and placement_status from mass assignment.
    """
    full_name: Optional[str] = None
    gender: Optional[str] = None
    department: Optional[str] = None
    batch: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    roll_number: Optional[str] = None
    ssc_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    hsc_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    degree_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    degree_type: Optional[str] = None
    work_experience: Optional[bool] = None
    etest_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    mba_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    specialisation: Optional[str] = None

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, v: Optional[str]) -> Optional[str]:
        if v and v not in ("Male", "Female", "Other", "M", "F"):
            raise ValueError("Gender must be 'Male', 'Female', or 'Other'")
        return v


# ---------------------------------------------------------------------------
# Academic Record Schemas
# ---------------------------------------------------------------------------

class AcademicRecordResponse(BaseModel):
    id: int
    student_profile_id: int
    ssc_percentage: Optional[float] = None
    ssc_board: Optional[str] = None
    hsc_percentage: Optional[float] = None
    hsc_board: Optional[str] = None
    hsc_stream: Optional[str] = None
    degree_percentage: Optional[float] = None
    degree_type: Optional[str] = None
    current_cgpa: Optional[float] = None
    active_backlogs: int = 0
    history_backlogs: int = 0
    aptitude_score: Optional[float] = None
    communication_rating: Optional[float] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AcademicRecordUpdate(BaseModel):
    ssc_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    ssc_board: Optional[str] = None
    hsc_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    hsc_board: Optional[str] = None
    hsc_stream: Optional[str] = None
    degree_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    degree_type: Optional[str] = None
    current_cgpa: Optional[float] = Field(None, ge=0.0, le=10.0)
    active_backlogs: Optional[int] = Field(0, ge=0, le=30)
    history_backlogs: Optional[int] = Field(0, ge=0, le=30)
    aptitude_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    communication_rating: Optional[float] = Field(None, ge=1.0, le=10.0)


# ---------------------------------------------------------------------------
# Skill Schemas
# ---------------------------------------------------------------------------

class StudentSkillResponse(BaseModel):
    id: int
    skill_id: int
    name: str
    skill_name: Optional[str] = None
    category: str
    proficiency: str

    model_config = {"from_attributes": True}


class StudentSkillCreate(BaseModel):
    name: Optional[str] = None
    skill_name: Optional[str] = None
    category: str = "Programming"  # Programming, Web, Database, Cloud & Tools, Core CS
    proficiency: str = "Intermediate"  # Beginner, Intermediate, Advanced

    @model_validator(mode="before")
    @classmethod
    def check_name_and_proficiency(cls, values):
        if isinstance(values, dict):
            raw_name = values.get("name") if values.get("name") is not None else values.get("skill_name")
            if raw_name is None or not str(raw_name).strip():
                raise ValueError("Skill name cannot be empty")
            values["name"] = str(raw_name).strip()

            prof = values.get("proficiency")
            prof_level = values.get("proficiency_level")
            if not prof and prof_level:
                level_map = {1: "Beginner", 2: "Beginner", 3: "Intermediate", 4: "Advanced", 5: "Advanced"}
                values["proficiency"] = level_map.get(prof_level, "Intermediate")
            elif prof:
                values["proficiency"] = str(prof).strip().capitalize()
        return values

    @field_validator("proficiency")
    @classmethod
    def validate_proficiency(cls, v: str) -> str:
        if v not in ("Beginner", "Intermediate", "Advanced"):
            raise ValueError("Proficiency must be 'Beginner', 'Intermediate', or 'Advanced'")
        return v


# ---------------------------------------------------------------------------
# Project Schemas
# ---------------------------------------------------------------------------

class ProjectResponse(BaseModel):
    id: int
    title: str
    category: Optional[str] = None
    tech_stack: Optional[str] = None
    description: str
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    completed_date: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ProjectCreate(BaseModel):
    title: str
    category: Optional[str] = "Full-Stack Web"
    tech_stack: Optional[str] = None
    description: str
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    completed_date: Optional[str] = None


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    tech_stack: Optional[str] = None
    description: Optional[str] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    completed_date: Optional[str] = None


# ---------------------------------------------------------------------------
# Internship Schemas
# ---------------------------------------------------------------------------

class InternshipResponse(BaseModel):
    id: int
    title: str
    organization: str
    duration: Optional[str] = None
    description: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class InternshipCreate(BaseModel):
    title: str
    organization: str
    duration: Optional[str] = None
    description: Optional[str] = None


class InternshipUpdate(BaseModel):
    title: Optional[str] = None
    organization: Optional[str] = None
    duration: Optional[str] = None
    description: Optional[str] = None


# ---------------------------------------------------------------------------
# Activity & Certification Schemas
# ---------------------------------------------------------------------------

class ActivityResponse(BaseModel):
    id: int
    activity_type: str
    title: str
    organization: str
    duration: Optional[str] = None
    description: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ActivityCreate(BaseModel):
    activity_type: str = "Internship"  # Internship, Certification, Leadership, Extracurricular
    title: str
    organization: str
    duration: Optional[str] = None
    description: Optional[str] = None


class ActivityUpdate(BaseModel):
    activity_type: Optional[str] = None
    title: Optional[str] = None
    organization: Optional[str] = None
    duration: Optional[str] = None
    description: Optional[str] = None


# ---------------------------------------------------------------------------
# Prediction History Schema
# ---------------------------------------------------------------------------

class PredictionHistoryResponse(BaseModel):
    id: int
    student_profile_id: Optional[int] = None
    user_id: Optional[int] = None
    predicted_outcome: str
    placement_probability: Optional[float] = None
    input_features: Optional[str] = None
    input_features_json: Optional[str] = None
    shap_explanation: Optional[str] = None
    model_version: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
