import os
from datetime import datetime, timedelta, timezone

ACCESS_TOKEN_EXPIRE_MINUTES = 30
MAX_LOGIN_ATTEMPTS = 3
LOCKOUT_DURATION_SECONDS = 900
HASH_ALGORITHM = "argon2id"


def create_session_token(user_id: str, role: str = "member") -> dict:
    """Issues a short-lived session token with strict 30-minute TTL."""
    if not user_id:
        raise ValueError("user_id cannot be empty")
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "sub": user_id,
        "role": role,
        "alg": HASH_ALGORITHM,
        "exp": expires_at.isoformat(),
    }


def get_db_pool_size() -> int:
    """Reads DB pool size from environment, defaulting to 10 connections."""
    return int(os.getenv("DB_POOL_SIZE", "10"))
