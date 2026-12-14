"""密码哈希与 JWT 签发/校验。"""

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from core.config import JWT_EXPIRE_MINUTES, JWT_SECRET

PBKDF2_ITERATIONS = 200_000
ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    """PBKDF2-SHA256 加盐哈希，返回 self-describing 字符串。"""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), PBKDF2_ITERATIONS
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """用 hmac.compare_digest 常数时间比较，防时序攻击。"""
    try:
        algo, iterations, salt, expected = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt), int(iterations)
        )
        return hmac.compare_digest(digest.hex(), expected)
    except (ValueError, TypeError):
        return False


def create_access_token(username: str) -> str:
    """签发 HS256 JWT，sub=用户名，带过期时间。"""
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


def decode_access_token(token: str) -> str:
    """校验并返回 username；无效或过期抛 jwt.PyJWTError。"""
    payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
    return payload["sub"]
