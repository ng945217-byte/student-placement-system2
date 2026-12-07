"""
dependencies.py — FastAPI dependency injection for server-side authentication and authorization.
"""

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.models.revoked_token import RevokedToken

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user_with_token(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> tuple[User, str, dict]:
    """
    Validates the bearer token, checks revocation, and returns (user, token, payload).
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    # Check token revocation
    jti = payload.get("jti")
    if jti:
        is_revoked = db.query(RevokedToken).filter(RevokedToken.jti == jti).first() is not None
        if is_revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked. Please log in again.",
                headers={"WWW-Authenticate": "Bearer"},
            )

    email: str = payload.get("sub")
    if email is None:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive or suspended",
        )

    return user, token, payload


def get_current_user(
    auth_data: tuple[User, str, dict] = Depends(get_current_user_with_token),
) -> User:
    """Dependency: Returns the validated User model"""
    user, _token, _payload = auth_data
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency: Ensures current user has administrative permissions.
    Server-side authorization boundary.
    """
    if current_user.role not in ("admin", "tpo"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrative privileges required to access this resource",
        )
    return current_user


def require_student(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency: Ensures current user has student permissions.
    """
    if current_user.role != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student workspace access required",
        )
    return current_user


def get_client_ip(request: Request) -> str:
    """Extracts client IP for audit logging"""
    client_host = request.client.host if request.client else "unknown"
    # Honor forwarded IP header if present
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return client_host
