import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True, encoding="utf-8-sig")


def _env_str(key: str, default: str = "", strip_spaces: bool = False) -> str:
    value = os.getenv(key)
    if value is None or value.strip() == "":
        value = default
    value = value.strip()
    return value.replace(" ", "") if strip_spaces else value


def _env_int(key: str, default: int) -> int:
    raw = os.getenv(key)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw.strip())
    except ValueError:
        return default


APP_NAME = "LogiTrack Pro"

DB_CONFIG = {
    "host": _env_str("DB_HOST", "localhost"),
    "port": _env_int("DB_PORT", 3306),
    "user": _env_str("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "123456"),
    "database": _env_str("DB_NAME", "logistics_db"),
    "connection_timeout": 5,
}

APP_USERNAME = _env_str("APP_USERNAME", "admin")
APP_PASSWORD = os.getenv("APP_PASSWORD", "123")
APP_ADMIN_EMAIL = _env_str("APP_ADMIN_EMAIL", "admin@logitrack.com")

# Authentication & OTP security settings
OTP_EXPIRE_MINUTES = _env_int("OTP_EXPIRE_MINUTES", 5)
OTP_RESEND_COOLDOWN_SECONDS = _env_int("OTP_RESEND_COOLDOWN_SECONDS", 60)
MAX_OTP_ATTEMPTS = _env_int("MAX_OTP_ATTEMPTS", 5)
MIN_PASSWORD_LENGTH = _env_int("MIN_PASSWORD_LENGTH", 8)

# Gmail SMTP configuration (SSL on port 465) - credentials MUST come from .env
SMTP_CONFIG = {
    "host": _env_str("SMTP_HOST", "smtp.gmail.com"),
    "port": _env_int("SMTP_PORT", 465),
    "email": _env_str("SMTP_EMAIL") or _env_str("SMTP_USER"),
    "password": _env_str("SMTP_PASSWORD", "", strip_spaces=True),
    "from_name": _env_str("SMTP_FROM_NAME", "LogiTrack Pro"),
}

COLORS = {
    "navy": "#102746",
    "blue": "#1456B8",
    "bg": "#F3F6FB",
    "surface": "#FFFFFF",
    "text": "#17243A",
    "muted": "#6C7A90",
    "green": "#159B68",
    "orange": "#E99A22",
    "red": "#D94A50",
    "border": "#DFE6F0",
}
