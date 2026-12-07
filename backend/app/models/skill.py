from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Skill(Base):
    """
    Catalog of master skills (e.g., Python, SQL, Docker).
    """
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(String(50), nullable=False, default="Programming")  # Programming, Web, Database, Cloud & Tools, Core CS


class StudentSkill(Base):
    """
    Association between student profile and mastered skills with proficiency level.
    """
    __tablename__ = "student_skills"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_profile_id = Column(
        Integer,
        ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_id = Column(
        Integer,
        ForeignKey("skills.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    proficiency = Column(String(50), default="Intermediate", nullable=False)  # Beginner, Intermediate, Advanced
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint("student_profile_id", "skill_id", name="uq_student_skill"),
    )

    student_profile = relationship("StudentProfile", back_populates="skills")
    skill = relationship("Skill")
