from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class VerifiedPlacementOutcome(Base):
    """
    Ground-truth verified placement offers and packages from institutional drives.
    """
    __tablename__ = "verified_placement_outcomes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_profile_id = Column(
        Integer,
        ForeignKey("student_profiles.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    company = Column(String(255), nullable=False)
    package_lpa = Column(Float, nullable=False)
    role_title = Column(String(255), nullable=True, default="Associate Software Engineer")
    offer_date = Column(String(100), nullable=True)
    status = Column(String(50), default="Verified", nullable=False)  # Verified, Provisional, Revoked
    verified_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    student_profile = relationship("StudentProfile", back_populates="placement_outcome")
    verified_by_user = relationship("User", foreign_keys=[verified_by_user_id])


# Alias for backward compatibility
PlacementOutcome = VerifiedPlacementOutcome

