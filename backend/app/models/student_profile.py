from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class StudentProfile(Base):
    """
    Stores the academic and career identity for a student user.
    """
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)

    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    roll_number = Column(String(50), unique=True, index=True, nullable=True)
    gender = Column(String(20), nullable=True)
    department = Column(String(100), nullable=True, default="Computer Science & Engineering")
    batch = Column(String(50), nullable=True, default="2023 - 2027")
    phone = Column(String(50), nullable=True)
    address = Column(String(255), nullable=True)
    placement_status = Column(String(50), default="Eligible", nullable=False)

    # Academic parameters (features for ML dataset and profile compatibility)
    ssc_percentage = Column(Float, nullable=True)
    hsc_percentage = Column(Float, nullable=True)
    degree_percentage = Column(Float, nullable=True)
    degree_type = Column(String(50), nullable=True)
    work_experience = Column(Boolean, default=False, nullable=False)
    etest_percentage = Column(Float, nullable=True)
    mba_percentage = Column(Float, nullable=True)
    specialisation = Column(String(100), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    user = relationship("User", back_populates="student_profile")
    academics = relationship("AcademicRecord", back_populates="student_profile", uselist=False, cascade="all, delete-orphan")
    skills = relationship("StudentSkill", back_populates="student_profile", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="student_profile", cascade="all, delete-orphan")
    internships = relationship("Internship", back_populates="student_profile", cascade="all, delete-orphan")
    certifications = relationship("Certification", back_populates="student_profile", cascade="all, delete-orphan")
    activities = relationship("ExtracurricularActivity", back_populates="student_profile", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="student_profile", cascade="all, delete-orphan")
    placement_outcome = relationship("VerifiedPlacementOutcome", back_populates="student_profile", uselist=False, cascade="all, delete-orphan")
