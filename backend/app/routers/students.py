"""
students.py — Student portal router.
All routes strictly require role == 'student'.
Identity is derived from authenticated principal; access to other students' records is impossible.
"""

from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.dependencies import require_student
from app.models.user import User
from app.schemas.student import (
    StudentProfileResponse,
    StudentWithProfileResponse,
    StudentProfileUpdate,
    AcademicRecordResponse,
    AcademicRecordUpdate,
    StudentSkillResponse,
    StudentSkillCreate,
    ProjectResponse,
    ProjectCreate,
    ProjectUpdate,
    InternshipResponse,
    InternshipCreate,
    InternshipUpdate,
    ActivityResponse,
    ActivityCreate,
    ActivityUpdate,
    PredictionHistoryResponse,
)
from app.schemas.auth import MessageResponse
from app.services import student_service

router = APIRouter()


# ---------------------------------------------------------------------------
# Profile & Personal Information
# ---------------------------------------------------------------------------

@router.get("/me", response_model=StudentWithProfileResponse, summary="Get own profile")
def get_my_profile(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return StudentWithProfileResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        profile=StudentProfileResponse.model_validate(profile),
    )


@router.patch("/me", response_model=StudentProfileResponse, summary="Partial update of own profile")
def patch_my_profile(
    data: StudentProfileUpdate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.update_profile(db, current_user.id, data)
    return profile


@router.put("/me", response_model=StudentProfileResponse, summary="Update own profile")
def put_my_profile(
    data: StudentProfileUpdate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.update_profile(db, current_user.id, data)
    return profile


# ---------------------------------------------------------------------------
# Academic Records
# ---------------------------------------------------------------------------

@router.get("/me/academics", response_model=AcademicRecordResponse, summary="Get own academics")
def get_my_academics(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.get_or_create_academics(db, profile.id)


@router.put("/me/academics", response_model=AcademicRecordResponse, summary="Update own academics")
def update_my_academics(
    data: AcademicRecordUpdate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.update_academics(db, profile.id, data)


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

@router.get("/me/skills", response_model=List[StudentSkillResponse], summary="List own skills")
def get_my_skills(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.get_skills(db, profile.id)


@router.post(
    "/me/skills",
    response_model=StudentSkillResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add new skill to profile",
)
def add_my_skill_post(
    data: StudentSkillCreate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.add_skill(db, profile.id, data)


@router.put("/me/skills", response_model=StudentSkillResponse, summary="Add or update skill")
def add_my_skill(
    data: StudentSkillCreate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.add_or_update_skill(db, profile.id, data)


@router.delete("/me/skills/{skill_id}", response_model=MessageResponse, summary="Delete skill")
def delete_my_skill(
    skill_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    student_service.delete_skill(db, profile.id, skill_id)
    return MessageResponse(message="Skill successfully removed")


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------

@router.get("/me/projects", response_model=List[ProjectResponse], summary="List own projects")
def get_my_projects(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.get_projects(db, profile.id)


@router.post("/me/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED, summary="Create project")
def create_my_project(
    data: ProjectCreate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.create_project(db, profile.id, data)


@router.put("/me/projects/{project_id}", response_model=ProjectResponse, summary="Update project")
def update_my_project(
    project_id: int,
    data: ProjectUpdate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.update_project(db, profile.id, project_id, data)


@router.delete("/me/projects/{project_id}", response_model=MessageResponse, summary="Delete project")
def delete_my_project(
    project_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    student_service.delete_project(db, profile.id, project_id)
    return MessageResponse(message="Project successfully deleted")


# ---------------------------------------------------------------------------
# Internships
# ---------------------------------------------------------------------------

@router.get("/me/internships", response_model=List[InternshipResponse], summary="List own internships")
def get_my_internships(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.get_internships(db, profile.id)


@router.post("/me/internships", response_model=InternshipResponse, status_code=status.HTTP_201_CREATED, summary="Add internship")
def create_my_internship(
    data: InternshipCreate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.create_internship(db, profile.id, data)


@router.put("/me/internships/{internship_id}", response_model=InternshipResponse, summary="Update internship")
def update_my_internship(
    internship_id: int,
    data: InternshipUpdate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.update_internship(db, profile.id, internship_id, data)


@router.delete("/me/internships/{internship_id}", response_model=MessageResponse, summary="Delete internship")
def delete_my_internship(
    internship_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    student_service.delete_internship(db, profile.id, internship_id)
    return MessageResponse(message="Internship successfully deleted")


# ---------------------------------------------------------------------------
# Extracurricular & Certifications Activities
# ---------------------------------------------------------------------------

@router.get("/me/activities", response_model=List[ActivityResponse], summary="List own activities")
def get_my_activities(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.get_activities(db, profile.id)


@router.post("/me/activities", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED, summary="Add activity")
def create_my_activity(
    data: ActivityCreate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.create_activity(db, profile.id, data)


@router.put("/me/activities/{activity_id}", response_model=ActivityResponse, summary="Update activity")
def update_my_activity(
    activity_id: int,
    data: ActivityUpdate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.update_activity(db, profile.id, activity_id, data)


@router.delete("/me/activities/{activity_id}", response_model=MessageResponse, summary="Delete activity")
def delete_my_activity(
    activity_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    student_service.delete_activity(db, profile.id, activity_id)
    return MessageResponse(message="Activity successfully deleted")


# ---------------------------------------------------------------------------
# Prediction History
# ---------------------------------------------------------------------------

@router.get("/me/history", response_model=List[PredictionHistoryResponse], summary="Get prediction history")
def get_my_prediction_history(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    profile = student_service.get_profile_by_user_id(db, current_user.id)
    return student_service.get_prediction_history(db, profile.id)
