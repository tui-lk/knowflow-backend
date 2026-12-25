import os

from dotenv import load_dotenv

load_dotenv()


def _required(name: str, min_length: int = 1) -> str:
    value = (os.getenv(name) or "").strip()
    if len(value) < min_length:
        raise RuntimeError(f"{name} must be set and at least {min_length} characters")
    return value


DEEPSEEK_KEY = os.getenv("DEEPSEEK_API_KEY")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = _required("DB_USER")
DB_PASSWORD = _required("DB_PASSWORD", 8)
DB_NAME = _required("DB_NAME")
JWT_SECRET = _required("JWT_SECRET", 32)
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")
