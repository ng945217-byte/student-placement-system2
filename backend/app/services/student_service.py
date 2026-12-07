"""
student_service.py — Service layer for student profile, academics, skills, projects, and activities.
Enforces strict ownership: operations only affect records matching student_profile_id.
"""

from typing import Optional, List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.student_profile import StudentProfile
from app.models.academic_record import AcademicRecord
from app.models.skill import Skill, StudentSkill
from app.models.project import Project
from app.models.internship import Internship
from app.models.activity import ExtracurricularActivity
from app.models.prediction import Prediction
from app.schemas.student import (
    StudentProfileUpdate,
    AcademicRecordUpdate,
    StudentSkillCreate,
    ProjectCreate,
    ProjectUpdate,
    InternshipCreate,
    InternshipUpdate,
    ActivityCreate,
    ActivityUpdate,
)


def get_profile_by_user_id(db: Session, user_id: int) -> StudentProfile:
    """Fetches student profile for a user or raises 404"""
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found",
        )
    return profile


def update_profile(
    db: Session,
    user_id: int,
    data: StudentProfileUpdate,
) -> StudentProfile:
    """Updates permitted personal profile fields for the student"""
    profile = get_profile_by_user_id(db, user_id)

    # Check roll number uniqueness if changed
    if data.roll_number and data.roll_number != profile.roll_number:
        existing = db.query(StudentProfile).filter(
            StudentProfile.roll_number == data.roll_number,
            StudentProfile.id != profile.id,
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Roll number '{data.roll_number}' is already assigned to another student",
            )

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(profile, field, val)

    # Sync full_name to user account
    if "full_name" in update_dict and update_dict["full_name"]:
        user = db.query(User).filter(User.id == profile.user_id).first()
        if user:
            user.full_name = update_dict["full_name"]

    # Sync academic fields to AcademicRecord if present
    if profile.academics:
        for f in ["ssc_percentage", "hsc_percentage", "degree_percentage", "degree_type"]:
            if f in update_dict and update_dict[f] is not None:
                setattr(profile.academics, f, update_dict[f])

    db.commit()
    db.refresh(profile)
    return profile


def get_or_create_academics(db: Session, student_profile_id: int) -> AcademicRecord:
    """Retrieves or initializes academic records for the profile"""
    academics = db.query(AcademicRecord).filter(
        AcademicRecord.student_profile_id == student_profile_id
    ).first()

    if not academics:
        academics = AcademicRecord(
            student_profile_id=student_profile_id,
            current_cgpa=0.0,
            active_backlogs=0,
            history_backlogs=0,
        )
        db.add(academics)
        db.commit()
        db.refresh(academics)

    return academics


def update_academics(
    db: Session,
    student_profile_id: int,
    data: AcademicRecordUpdate,
) -> AcademicRecord:
    """Updates academic performance and eligibility metrics"""
    academics = get_or_create_academics(db, student_profile_id)

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(academics, field, val)

    # Bidirectionally sync shared fields to student_profile
    profile = db.query(StudentProfile).filter(StudentProfile.id == student_profile_id).first()
    if profile:
        for f in ["ssc_percentage", "hsc_percentage", "degree_percentage", "degree_type"]:
            if f in update_dict and update_dict[f] is not None:
                setattr(profile, f, update_dict[f])

    db.commit()
    db.refresh(academics)
    return academics


# ---------------------------------------------------------------------------
# Skills Management
# ---------------------------------------------------------------------------

def get_skills(db: Session, student_profile_id: int) -> List[dict]:
    """Returns list of student's verified skills"""
    records = db.query(StudentSkill).filter(
        StudentSkill.student_profile_id == student_profile_id
    ).all()

    result = []
    for r in records:
        skill_name = r.skill.name if r.skill else "Unknown"
        result.append({
            "id": r.id,
            "skill_id": r.skill_id,
            "name": skill_name,
            "skill_name": skill_name,
            "category": r.skill.category if r.skill else "General",
            "proficiency": r.proficiency,
        })
    return result


def add_skill(
    db: Session,
    student_profile_id: int,
    data: StudentSkillCreate,
) -> dict:
    """Adds a new verified skill to student profile; rejects duplicate skills with 409 Conflict."""
    skill_name_clean = data.name.strip()

    # Check if student already has this skill associated with their profile
    existing_student_skill = (
        db.query(StudentSkill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(
            StudentSkill.student_profile_id == student_profile_id,
            Skill.name.ilike(skill_name_clean),
        )
        .first()
    )
    if existing_student_skill:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Skill '{skill_name_clean}' already exists in your profile.",
        )

    # Find or create skill in master catalog
    skill = db.query(Skill).filter(Skill.name.ilike(skill_name_clean)).first()
    if not skill:
        skill = Skill(name=skill_name_clean, category=data.category)
        db.add(skill)
        db.flush()

    student_skill = StudentSkill(
        student_profile_id=student_profile_id,
        skill_id=skill.id,
        proficiency=data.proficiency,
    )
    db.add(student_skill)
    db.commit()
    db.refresh(student_skill)

    return {
        "id": student_skill.id,
        "skill_id": skill.id,
        "name": skill.name,
        "skill_name": skill.name,
        "category": skill.category,
        "proficiency": student_skill.proficiency,
    }


def add_or_update_skill(
    db: Session,
    student_profile_id: int,
    data: StudentSkillCreate,
) -> dict:
    """Adds a skill to the student portfolio or updates proficiency (for idempotent PUT requests)"""
    skill_name_clean = data.name.strip()

    # Find or create skill in master catalog
    skill = db.query(Skill).filter(Skill.name.ilike(skill_name_clean)).first()
    if not skill:
        skill = Skill(name=skill_name_clean, category=data.category)
        db.add(skill)
        db.flush()

    # Check student association
    student_skill = db.query(StudentSkill).filter(
        StudentSkill.student_profile_id == student_profile_id,
        StudentSkill.skill_id == skill.id,
    ).first()

    if student_skill:
        student_skill.proficiency = data.proficiency
    else:
        student_skill = StudentSkill(
            student_profile_id=student_profile_id,
            skill_id=skill.id,
            proficiency=data.proficiency,
        )
        db.add(student_skill)

    db.commit()
    db.refresh(student_skill)

    return {
        "id": student_skill.id,
        "skill_id": skill.id,
        "name": skill.name,
        "skill_name": skill.name,
        "category": skill.category,
        "proficiency": student_skill.proficiency,
    }


def delete_skill(db: Session, student_profile_id: int, student_skill_id: int):
    """Deletes a skill from student portfolio with ownership check"""
    record = db.query(StudentSkill).filter(
        StudentSkill.id == student_skill_id,
        StudentSkill.student_profile_id == student_profile_id,
    ).first()

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill record not found or does not belong to you",
        )

    db.delete(record)
    db.commit()


# ---------------------------------------------------------------------------
# Projects CRUD
# ---------------------------------------------------------------------------

def get_projects(db: Session, student_profile_id: int) -> List[Project]:
    return db.query(Project).filter(
        Project.student_profile_id == student_profile_id
    ).order_by(Project.created_at.desc()).all()


def create_project(
    db: Session,
    student_profile_id: int,
    data: ProjectCreate,
) -> Project:
    project = Project(
        student_profile_id=student_profile_id,
        title=data.title,
        category=data.category,
        tech_stack=data.tech_stack,
        description=data.description,
        github_url=data.github_url,
        live_url=data.live_url,
        completed_date=data.completed_date,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project(
    db: Session,
    student_profile_id: int,
    project_id: int,
    data: ProjectUpdate,
) -> Project:
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.student_profile_id == student_profile_id,
    ).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found or does not belong to you",
        )

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(project, field, val)

    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, student_profile_id: int, project_id: int):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.student_profile_id == student_profile_id,
    ).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found or does not belong to you",
        )

    db.delete(project)
    db.commit()


# ---------------------------------------------------------------------------
# Internships CRUD
# ---------------------------------------------------------------------------

def get_internships(db: Session, student_profile_id: int) -> List[Internship]:
    return db.query(Internship).filter(
        Internship.student_profile_id == student_profile_id
    ).order_by(Internship.created_at.desc()).all()


def create_internship(
    db: Session,
    student_profile_id: int,
    data: InternshipCreate,
) -> Internship:
    internship = Internship(
        student_profile_id=student_profile_id,
        title=data.title,
        organization=data.organization,
        duration=data.duration,
        description=data.description,
    )
    db.add(internship)
    profile = db.query(StudentProfile).filter(StudentProfile.id == student_profile_id).first()
    if profile:
        profile.work_experience = True
    db.commit()
    db.refresh(internship)
    return internship


def update_internship(
    db: Session,
    student_profile_id: int,
    internship_id: int,
    data: InternshipUpdate,
) -> Internship:
    internship = db.query(Internship).filter(
        Internship.id == internship_id,
        Internship.student_profile_id == student_profile_id,
    ).first()

    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Internship not found or does not belong to you",
        )

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(internship, field, val)

    db.commit()
    db.refresh(internship)
    return internship


def delete_internship(db: Session, student_profile_id: int, internship_id: int):
    internship = db.query(Internship).filter(
        Internship.id == internship_id,
        Internship.student_profile_id == student_profile_id,
    ).first()

    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Internship not found or does not belong to you",
        )

    db.delete(internship)
    db.commit()


# ---------------------------------------------------------------------------
# Extracurricular Activities CRUD
# ---------------------------------------------------------------------------

def get_activities(db: Session, student_profile_id: int) -> List[ExtracurricularActivity]:
    return db.query(ExtracurricularActivity).filter(
        ExtracurricularActivity.student_profile_id == student_profile_id
    ).order_by(ExtracurricularActivity.created_at.desc()).all()


def create_activity(
    db: Session,
    student_profile_id: int,
    data: ActivityCreate,
) -> ExtracurricularActivity:
    activity = ExtracurricularActivity(
        student_profile_id=student_profile_id,
        activity_type=data.activity_type,
        title=data.title,
        organization=data.organization,
        duration=data.duration,
        description=data.description,
    )
    db.add(activity)

    # If activity is an Internship, also record in Internship table and set work_experience = True
    if data.activity_type and data.activity_type.lower() == "internship":
        profile = db.query(StudentProfile).filter(StudentProfile.id == student_profile_id).first()
        if profile:
            profile.work_experience = True
        internship = Internship(
            student_profile_id=student_profile_id,
            title=data.title,
            organization=data.organization,
            duration=data.duration,
            description=data.description,
        )
        db.add(internship)

    db.commit()
    db.refresh(activity)
    return activity


def update_activity(
    db: Session,
    student_profile_id: int,
    activity_id: int,
    data: ActivityUpdate,
) -> ExtracurricularActivity:
    activity = db.query(ExtracurricularActivity).filter(
        ExtracurricularActivity.id == activity_id,
        ExtracurricularActivity.student_profile_id == student_profile_id,
    ).first()

    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity record not found or does not belong to you",
        )

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(activity, field, val)

    db.commit()
    db.refresh(activity)
    return activity


def delete_activity(db: Session, student_profile_id: int, activity_id: int):
    activity = db.query(ExtracurricularActivity).filter(
        ExtracurricularActivity.id == activity_id,
        ExtracurricularActivity.student_profile_id == student_profile_id,
    ).first()

    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity record not found or does not belong to you",
        )

    db.delete(activity)
    db.commit()


def get_prediction_history(db: Session, student_profile_id: int) -> List[Prediction]:
    return db.query(Prediction).filter(
        Prediction.student_profile_id == student_profile_id
    ).order_by(Prediction.created_at.desc()).all()
