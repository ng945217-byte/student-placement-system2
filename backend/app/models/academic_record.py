from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class AcademicRecord(Base):
    """
    Stores comprehensive secondary, pre-university, and undergraduate academic records.
    """
    __tablename__ = "academic_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_profile_id = Column(
        Integer,
        ForeignKey("student_profiles.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    ssc_percentage = Column(Float, nullable=True)
    ssc_board = Column(String(100), nullable=True)
    hsc_percentage = Column(Float, nullable=True)
    hsc_board = Column(String(100), nullable=True)
    hsc_stream = Column(String(100), nullable=True)
    degree_percentage = Column(Float, nullable=True)
    degree_type = Column(String(100), nullable=True)
    current_cgpa = Column(Float, nullable=True)
    active_backlogs = Column(Integer, default=0, nullable=False)
    history_backlogs = Column(Integer, default=0, nullable=False)
    aptitude_score = Column(Float, nullable=True)
    communication_rating = Column(Float, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    student_profile = relationship("StudentProfile", back_populates="academics")
