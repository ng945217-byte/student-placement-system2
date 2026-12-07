"""
auth.py — Pydantic schemas for authentication and account security.
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, field_validator


class UserRegisterRequest(BaseModel):
    """
    Request body for POST /api/v1/auth/register.
    Public registration is strictly restricted to the 'student' role.
    No client-supplied role or account status is accepted.
    """
    full_name: str
    email: EmailStr
    password: str
    department: Optional[str] = "Computer Science & Engineering"
    roll_number: Optional[str] = None
    role: Optional[str] = "student"

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: Optional[str]) -> str:
        if v and v != "student":
            raise ValueError("Public registration is restricted to student accounts; admin role is rejected")
        return "student"

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Full name must be at least 2 characters")
        if len(v) > 100:
            raise ValueError("Full name must not exceed 100 characters")
        return v

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        if len(v) > 128:
            raise ValueError("Password must not exceed 128 characters")
        return v


class UserLoginRequest(BaseModel):
    """Request body for POST /api/v1/auth/login"""
    email: EmailStr
    password: str


class PasswordChangeRequest(BaseModel):
    """Request body for POST /api/v1/auth/change-password"""
    current_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("New password must be at least 6 characters")
        if len(v) > 128:
            raise ValueError("New password must not exceed 128 characters")
        return v


class UserResponse(BaseModel):
    """
    Public user schema.
    Hashed password is NEVER included in any response.
    """
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """Response returned upon successful authentication"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class MessageResponse(BaseModel):
    """Standard message response"""
    message: str
