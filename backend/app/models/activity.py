from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class ExtracurricularActivity(Base):
    """
    Leadership roles, hackathon achievements, and student societies.
    """
    __tablename__ = "extracurricular_activities"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_profile_id = Column(
        Integer,
        ForeignKey("student_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    activity_type = Column(String(100), nullable=False, default="Leadership")  # Leadership, Hackathon, Society, Sports
    title = Column(String(255), nullable=False)
    organization = Column(String(255), nullable=False)
    duration = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    student_profile = relationship("StudentProfile", back_populates="activities")
