"""
security.py — Argon2id password hashing and JWT token lifecycle utilities.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Any
import uuid
from jose import JWTError, jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError
from passlib.context import CryptContext
from app.config import get_settings

settings = get_settings()

# Argon2id password hasher (RFC 9106 recommended parameters)
argon2_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
)

# Optional fallback context for verifying legacy bcrypt hashes if present
legacy_bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """
    Hash a plain-text password using Argon2id.
    Returns the Argon2id hash string ($argon2id$v=19$...).
    """
    return argon2_hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify plain-text password against a stored hash.
    Supports Argon2id natively, with fallback for legacy bcrypt hashes.
    """
    if not hashed_password or not plain_password:
        return False

    # Check if hash is Argon2
    if hashed_password.startswith("$argon2"):
        try:
            return argon2_hasher.verify(hashed_password, plain_password)
        except (VerifyMismatchError, InvalidHashError):
            return False

    # Fallback check for legacy bcrypt ($2a$, $2b$, $2y$)
    if hashed_password.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return legacy_bcrypt_context.verify(plain_password, hashed_password)
        except Exception:
            return False

    return False


def create_access_token(
    data: dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> tuple[str, str, datetime]:
    """
    Create a signed JWT access token with a unique JTI (JWT ID).

    Returns:
        (token_string, jti, expire_datetime)
    """
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    jti = str(uuid.uuid4())

    to_encode.update({
        "exp": expire,
        "iat": now,
        "jti": jti,
    })

    token = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token, jti, expire


def decode_access_token(token: str) -> Optional[dict[str, Any]]:
    """
    Decode and verify JWT signature and expiration.
    Returns the payload dictionary or None if invalid.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
