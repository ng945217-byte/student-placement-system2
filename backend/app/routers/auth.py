"""
auth.py — Authentication router with Argon2id hashing and token lifecycle controls.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    PasswordChangeRequest,
    UserResponse,
    TokenResponse,
    MessageResponse,
)
from app.services import auth_service
from app.core.dependencies import (
    get_current_user,
    get_current_user_with_token,
    get_client_ip,
)
from app.models.user import User

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register student account",
)
def register(
    data: UserRegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Public registration strictly creates an authenticated Student account.
    Client-supplied admin roles are rejected/ignored by the schema.
    """
    ip_address = get_client_ip(request)
    user = auth_service.create_student_user(db, data, ip_address=ip_address)
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and obtain JWT bearer token",
)
def login(
    data: UserLoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Authenticates user using Argon2id password verification.
    Returns signed access token with JTI.
    """
    ip_address = get_client_ip(request)
    user = auth_service.authenticate_user(db, data.email, data.password, ip_address=ip_address)
    token = auth_service.create_token_for_user(user)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Revoke active token and terminate session",
)
def logout(
    auth_data: tuple[User, str, dict] = Depends(get_current_user_with_token),
    db: Session = Depends(get_db),
):
    """
    Revokes the current JWT ID (JTI) in SQLite to prevent reuse.
    """
    user, _token, payload = auth_data
    jti = payload.get("jti")
    exp_ts = payload.get("exp")
    expires_at = (
        datetime.fromtimestamp(exp_ts, tz=timezone.utc)
        if exp_ts
        else datetime.now(timezone.utc)
    )

    if jti:
        auth_service.revoke_token(db, jti, user.id, expires_at)

    return MessageResponse(message="Successfully logged out and session revoked")


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Fetch current authenticated principal",
)
def get_me(current_user: User = Depends(get_current_user)):
    """Returns the authenticated user identity derived from the server session."""
    return current_user


@router.post(
    "/change-password",
    response_model=MessageResponse,
    summary="Change account password",
)
def change_password(
    data: PasswordChangeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Verifies current password and updates to new Argon2id hash.
    """
    ip_address = get_client_ip(request)
    auth_service.change_password(
        db,
        current_user,
        data.current_password,
        data.new_password,
        ip_address=ip_address,
    )
    return MessageResponse(message="Password successfully updated")
