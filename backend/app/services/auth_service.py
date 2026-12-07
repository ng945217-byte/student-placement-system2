"""
auth_service.py — Business logic for user authentication, password management, and token lifecycle.
"""

from datetime import datetime, timezone, timedelta
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.academic_record import AcademicRecord
from app.models.revoked_token import RevokedToken
from app.models.audit_log import AuditLog
from app.schemas.auth import UserRegisterRequest
from app.core.security import hash_password, verify_password, create_access_token


def create_student_user(
    db: Session,
    data: UserRegisterRequest,
    ip_address: Optional[str] = None,
) -> User:
    """
    Registers a new student user.
    Enforces 'student' role strictly; creates profile and initial academic record in a transaction.
    """
    email_clean = data.email.strip().lower()

    # Check for existing email
    existing_user = db.query(User).filter(User.email == email_clean).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists",
        )

    # Check for duplicate roll number if provided
    if data.roll_number:
        existing_roll = db.query(StudentProfile).filter(StudentProfile.roll_number == data.roll_number.strip()).first()
        if existing_roll:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Roll number '{data.roll_number}' is already registered",
            )

    try:
        # Create User record with Argon2id hash
        new_user = User(
            email=email_clean,
            full_name=data.full_name.strip(),
            hashed_password=hash_password(data.password),
            role="student",  # Always forced to student
            is_active=True,
        )
        db.add(new_user)
        db.flush()  # Generate new_user.id

        # Create corresponding StudentProfile
        new_profile = StudentProfile(
            user_id=new_user.id,
            full_name=new_user.full_name,
            email=new_user.email,
            department=data.department or "Computer Science & Engineering",
            roll_number=data.roll_number.strip() if data.roll_number else None,
            batch="2023 - 2027",
            placement_status="Eligible",
        )
        db.add(new_profile)
        db.flush()

        # Create default empty AcademicRecord
        new_academic = AcademicRecord(
            student_profile_id=new_profile.id,
            current_cgpa=0.0,
            active_backlogs=0,
            history_backlogs=0,
        )
        db.add(new_academic)

        # Audit log entry (sanitized, no passwords)
        audit = AuditLog(
            user_id=new_user.id,
            action="STUDENT_REGISTRATION",
            target_type="user",
            target_id=str(new_user.id),
            details=f"Student account created for {new_user.email}",
            ip_address=ip_address,
        )
        db.add(audit)

        db.commit()
        db.refresh(new_user)
        return new_user
    except Exception as e:
        db.rollback()
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register user due to a database error",
        )


def authenticate_user(
    db: Session,
    email: str,
    password: str,
    ip_address: Optional[str] = None,
) -> User:
    """
    Verifies user credentials.
    Uses Argon2id password verification.
    """
    email_clean = email.strip().lower()

    # Brute-force lockout protection: block if >= 5 failed attempts in last 15 minutes
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=15)
    recent_failures = (
        db.query(AuditLog)
        .filter(
            AuditLog.action == "LOGIN_FAILURE",
            AuditLog.target_id == email_clean,
            AuditLog.created_at >= cutoff,
        )
        .count()
    )
    if recent_failures >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Account temporarily locked for 15 minutes.",
        )

    user = db.query(User).filter(User.email == email_clean).first()

    if not user or not verify_password(password, user.hashed_password):
        # Record failed login attempt in audit log
        audit = AuditLog(
            user_id=user.id if user else None,
            action="LOGIN_FAILURE",
            target_type="user",
            target_id=email_clean,
            details="Invalid credentials supplied",
            ip_address=ip_address,
        )
        db.add(audit)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive or disabled. Contact administrator.",
        )

    # Log successful login
    audit = AuditLog(
        user_id=user.id,
        action="LOGIN_SUCCESS",
        target_type="user",
        target_id=str(user.id),
        details=f"Authenticated as {user.role}",
        ip_address=ip_address,
    )
    db.add(audit)
    db.commit()

    return user


def create_token_for_user(user: User) -> str:
    """Creates a JWT access token for the given user"""
    token, _jti, _expire = create_access_token(
        data={"sub": user.email, "role": user.role, "user_id": user.id}
    )
    return token


def revoke_token(db: Session, jti: str, user_id: int, expires_at: datetime):
    """Adds a JWT token JTI to the revoked tokens blacklist"""
    existing = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()
    if not existing:
        revoked = RevokedToken(
            jti=jti,
            user_id=user_id,
            expires_at=expires_at,
        )
        db.add(revoked)
        db.commit()


def is_token_revoked(db: Session, jti: str) -> bool:
    """Checks if a JTI has been revoked"""
    if not jti:
        return False
    return db.query(RevokedToken).filter(RevokedToken.jti == jti).first() is not None


def change_password(
    db: Session,
    user: User,
    current_password: str,
    new_password: str,
    ip_address: Optional[str] = None,
):
    """
    Verifies existing password and updates to new Argon2id hash.
    """
    if not verify_password(current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    user.hashed_password = hash_password(new_password)

    audit = AuditLog(
        user_id=user.id,
        action="PASSWORD_CHANGE",
        target_type="user",
        target_id=str(user.id),
        details="User updated their account password",
        ip_address=ip_address,
    )
    db.add(audit)
    db.commit()


def create_admin_user(
    db: Session,
    email: str,
    password: str,
    full_name: str,
) -> User:
    """
    Creates or updates an administrator account (used for bootstrapping).
    """
    email_clean = email.strip().lower()
    existing = db.query(User).filter(User.email == email_clean).first()
    if existing:
        existing.role = "admin"
        existing.hashed_password = hash_password(password)
        existing.full_name = full_name
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing

    admin = User(
        email=email_clean,
        full_name=full_name,
        hashed_password=hash_password(password),
        role="admin",
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin
