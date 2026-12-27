import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta

import bcrypt

from config import (
    APP_ADMIN_EMAIL,
    APP_PASSWORD,
    APP_USERNAME,
    MAX_OTP_ATTEMPTS,
    MIN_PASSWORD_LENGTH,
    OTP_EXPIRE_MINUTES,
    OTP_RESEND_COOLDOWN_SECONDS,
)
from database.connection import execute, fetch_all, fetch_one
from services.email_service import send_otp_email

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
USERNAME_REGEX = re.compile(r"^[A-Za-z0-9_.\-]{3,50}$")
RESET_TOKEN_EXPIRE_MINUTES = 10
GENERIC_OTP_MESSAGE = (
    "If an account with that email exists, a 6-digit OTP has been sent. "
    f"It will expire in {OTP_EXPIRE_MINUTES} minutes."
)


# ---------------------------------------------------------------------------
# Password / OTP / Token hashing helpers (bcrypt with unique salt)
# ---------------------------------------------------------------------------
def _hash_secret(value: str) -> str:
    hashed = bcrypt.hashpw(value.encode("utf-8"), bcrypt.gensalt(rounds=12))
    return hashed.decode("utf-8")


def _verify_secret(value: str, stored_hash: str) -> bool:
    if not stored_hash:
        return False

    # Modern bcrypt hash ($2a$, $2b$, $2y$)
    if stored_hash.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return bcrypt.checkpw(value.encode("utf-8"), stored_hash.encode("utf-8"))
        except Exception:
            return False

    # Backward compatibility for existing PBKDF2 hashes already in MySQL
    if stored_hash.startswith("pbkdf2_sha256$"):
        try:
            _, salt, expected_digest = stored_hash.split("$", 2)
            candidate = hashlib.pbkdf2_hmac(
                "sha256",
                value.encode("utf-8"),
                salt.encode("utf-8"),
                100_000,
            ).hex()
            return hmac.compare_digest(candidate, expected_digest)
        except Exception:
            return False

    return False


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match((email or "").strip()))


# ---------------------------------------------------------------------------
# Schema initialization & safe incremental migration
# ---------------------------------------------------------------------------
def ensure_auth_tables() -> None:
    """Create auth tables if missing, add new OTP columns safely, and seed admin."""
    execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(100) NOT NULL,
            username VARCHAR(50) NOT NULL UNIQUE,
            email VARCHAR(120) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            role VARCHAR(30) NOT NULL DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """
    )

    execute(
        """
        CREATE TABLE IF NOT EXISTS password_reset_otps (
            otp_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            email VARCHAR(120) NOT NULL,
            otp_hash VARCHAR(255) NOT NULL,
            expires_at DATETIME NOT NULL,
            attempts INT NOT NULL DEFAULT 0,
            is_used TINYINT(1) NOT NULL DEFAULT 0,
            is_verified TINYINT(1) NOT NULL DEFAULT 0,
            verified_at DATETIME NULL,
            reset_token_hash VARCHAR(255) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        )
        """
    )

    # Safely add new columns if password_reset_otps already existed without them.
    existing_cols = {row["Field"] for row in fetch_all("DESCRIBE password_reset_otps")}
    if "is_verified" not in existing_cols:
        execute(
            "ALTER TABLE password_reset_otps "
            "ADD COLUMN is_verified TINYINT(1) NOT NULL DEFAULT 0 AFTER is_used"
        )
    if "verified_at" not in existing_cols:
        execute(
            "ALTER TABLE password_reset_otps "
            "ADD COLUMN verified_at DATETIME NULL AFTER is_verified"
        )
    if "reset_token_hash" not in existing_cols:
        execute(
            "ALTER TABLE password_reset_otps "
            "ADD COLUMN reset_token_hash VARCHAR(255) NULL AFTER verified_at"
        )

    existing_admin = fetch_one(
        "SELECT user_id FROM users WHERE username = %s OR email = %s",
        (APP_USERNAME, APP_ADMIN_EMAIL.lower()),
    )
    if not existing_admin:
        execute(
            """
            INSERT INTO users (full_name, username, email, password_hash, role)
            VALUES (%s, %s, %s, %s, 'admin')
            """,
            (
                "Administrator",
                APP_USERNAME,
                APP_ADMIN_EMAIL.lower(),
                _hash_secret(APP_PASSWORD),
            ),
        )


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
def authenticate_user(identifier: str, password: str) -> tuple[bool, dict | str]:
    identifier = (identifier or "").strip()
    if not identifier or not password:
        return False, "Please enter both username/email and password."

    try:
        ensure_auth_tables()
        user = fetch_one(
            """
            SELECT user_id, full_name, username, email, password_hash, role
            FROM users
            WHERE LOWER(username) = LOWER(%s) OR LOWER(email) = LOWER(%s)
            LIMIT 1
            """,
            (identifier, identifier),
        )
    except Exception as exc:
        return False, f"Database connection error: {exc}"

    if not user or not _verify_secret(password, user["password_hash"]):
        return False, "Incorrect username/email or password."

    # Silently upgrade legacy PBKDF2 hash to bcrypt on successful login.
    if not user["password_hash"].startswith(("$2a$", "$2b$", "$2y$")):
        try:
            execute(
                "UPDATE users SET password_hash = %s WHERE user_id = %s",
                (_hash_secret(password), user["user_id"]),
            )
        except Exception:
            pass

    safe_user = {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "username": user["username"],
        "email": user["email"],
        "role": user["role"],
    }
    return True, safe_user


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------
def register_user(
    full_name: str,
    username: str,
    email: str,
    password: str,
    confirm_password: str,
) -> tuple[bool, str]:
    full_name = (full_name or "").strip()
    username = (username or "").strip()
    email = (email or "").strip().lower()

    if not full_name:
        return False, "Full name is required."
    if len(full_name) < 2:
        return False, "Full name must be at least 2 characters."
    if not USERNAME_REGEX.match(username):
        return False, "Username must be 3-50 chars (letters, numbers, _, ., -)."
    if not is_valid_email(email):
        return False, "Please enter a valid email address."
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
    if password != confirm_password:
        return False, "Passwords do not match."

    try:
        ensure_auth_tables()

        existing_user = fetch_one(
            "SELECT user_id FROM users WHERE LOWER(username) = LOWER(%s) LIMIT 1",
            (username,),
        )
        if existing_user:
            return False, "This username is already taken."

        existing_email = fetch_one(
            "SELECT user_id FROM users WHERE LOWER(email) = LOWER(%s) LIMIT 1",
            (email,),
        )
        if existing_email:
            return False, "An account with this email already exists."

        execute(
            """
            INSERT INTO users (full_name, username, email, password_hash, role)
            VALUES (%s, %s, %s, %s, 'user')
            """,
            (full_name, username, email, _hash_secret(password)),
        )
        return True, "Account created successfully! You can now sign in."
    except Exception as exc:
        return False, f"Registration failed: {exc}"


# ---------------------------------------------------------------------------
# Forgot Password / Email OTP Flow
# ---------------------------------------------------------------------------
def request_password_reset_otp(email: str) -> tuple[bool, str]:
    """Generate a 6-digit OTP, enforce 60s resend cooldown, hash it, and email it.

    Public responses do not reveal whether the email address is registered.
    """
    email = (email or "").strip().lower()
    if not is_valid_email(email):
        return False, "Please enter a valid email address."

    try:
        ensure_auth_tables()
        user = fetch_one(
            "SELECT user_id, full_name, email FROM users WHERE LOWER(email) = LOWER(%s) LIMIT 1",
            (email,),
        )
    except Exception as exc:
        return False, f"Database connection error: {exc}"

    if not user:
        # Anti-enumeration: do not reveal whether the email exists.
        return True, GENERIC_OTP_MESSAGE

    # Enforce server-side resend cooldown.
    try:
        latest = fetch_one(
            """
            SELECT created_at
            FROM password_reset_otps
            WHERE user_id = %s
            ORDER BY created_at DESC, otp_id DESC
            LIMIT 1
            """,
            (user["user_id"],),
        )
        if latest and latest["created_at"]:
            elapsed = (datetime.now() - latest["created_at"]).total_seconds()
            if elapsed < OTP_RESEND_COOLDOWN_SECONDS:
                wait_sec = int(OTP_RESEND_COOLDOWN_SECONDS - elapsed)
                return False, f"Please wait {wait_sec} second(s) before requesting a new OTP."
    except Exception as exc:
        return False, f"Database error: {exc}"

    otp_code = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = datetime.now() + timedelta(minutes=OTP_EXPIRE_MINUTES)

    # Send email first via Gmail SMTP SSL; store OTP only after delivery succeeds.
    sent, mail_msg = send_otp_email(user["email"], otp_code, user["full_name"])
    if not sent:
        return False, mail_msg

    try:
        # Invalidate any previous unused OTPs for this user.
        execute(
            """
            UPDATE password_reset_otps
            SET is_used = 1, reset_token_hash = NULL
            WHERE user_id = %s AND (is_used = 0 OR reset_token_hash IS NOT NULL)
            """,
            (user["user_id"],),
        )
        execute(
            """
            INSERT INTO password_reset_otps (user_id, email, otp_hash, expires_at)
            VALUES (%s, %s, %s, %s)
            """,
            (user["user_id"], user["email"], _hash_secret(otp_code), expires_at),
        )
    except Exception as exc:
        return False, f"OTP email was sent, but failed to store OTP: {exc}"

    return True, GENERIC_OTP_MESSAGE


def verify_reset_otp(email: str, otp_code: str) -> tuple[bool, str, str | None]:
    """Verify a 6-digit OTP. On success, immediately invalidate the OTP and return a
    single-use reset_token required for changing the password.
    """
    email = (email or "").strip().lower()
    otp_code = (otp_code or "").strip()

    if not re.fullmatch(r"\d{6}", otp_code):
        return False, "Please enter the 6-digit numeric OTP.", None

    try:
        ensure_auth_tables()
        record = fetch_one(
            """
            SELECT otp_id, otp_hash, expires_at, attempts
            FROM password_reset_otps
            WHERE LOWER(email) = LOWER(%s) AND is_used = 0
            ORDER BY created_at DESC, otp_id DESC
            LIMIT 1
            """,
            (email,),
        )
    except Exception as exc:
        return False, f"Database connection error: {exc}", None

    if not record:
        return False, "Invalid or expired OTP. Please request a new OTP.", None

    if datetime.now() > record["expires_at"]:
        execute(
            "UPDATE password_reset_otps SET is_used = 1 WHERE otp_id = %s",
            (record["otp_id"],),
        )
        return False, "This OTP has expired. Please request a new one.", None

    if record["attempts"] >= MAX_OTP_ATTEMPTS:
        execute(
            "UPDATE password_reset_otps SET is_used = 1 WHERE otp_id = %s",
            (record["otp_id"],),
        )
        return False, "Too many incorrect attempts. Please request a new OTP.", None

    if not _verify_secret(otp_code, record["otp_hash"]):
        new_attempts = record["attempts"] + 1
        if new_attempts >= MAX_OTP_ATTEMPTS:
            execute(
                "UPDATE password_reset_otps SET attempts = %s, is_used = 1 WHERE otp_id = %s",
                (new_attempts, record["otp_id"]),
            )
            return False, "Too many incorrect attempts. This OTP is now invalid.", None
        execute(
            "UPDATE password_reset_otps SET attempts = %s WHERE otp_id = %s",
            (new_attempts, record["otp_id"]),
        )
        remaining = MAX_OTP_ATTEMPTS - new_attempts
        return False, f"Incorrect OTP. {remaining} attempt(s) remaining.", None

    # Invalidate OTP immediately and issue a single-use password reset token.
    reset_token = secrets.token_urlsafe(32)
    try:
        execute(
            """
            UPDATE password_reset_otps
            SET is_used = 1, is_verified = 1, verified_at = %s, reset_token_hash = %s
            WHERE otp_id = %s
            """,
            (datetime.now(), _hash_secret(reset_token), record["otp_id"]),
        )
    except Exception as exc:
        return False, f"Database error while verifying OTP: {exc}", None

    return True, "OTP verified successfully. Please set your new password.", reset_token


def reset_password_with_token(
    email: str,
    reset_token: str,
    new_password: str,
    confirm_password: str,
) -> tuple[bool, str]:
    """Reset password only if a valid, unused post-OTP reset_token is supplied."""
    email = (email or "").strip().lower()
    if not reset_token:
        return False, "OTP verification is required before resetting your password."
    if len(new_password) < MIN_PASSWORD_LENGTH:
        return False, f"New password must be at least {MIN_PASSWORD_LENGTH} characters long."
    if new_password != confirm_password:
        return False, "Passwords do not match."

    try:
        ensure_auth_tables()
        record = fetch_one(
            """
            SELECT otp_id, user_id, verified_at, reset_token_hash
            FROM password_reset_otps
            WHERE LOWER(email) = LOWER(%s)
              AND is_verified = 1
              AND reset_token_hash IS NOT NULL
            ORDER BY verified_at DESC, otp_id DESC
            LIMIT 1
            """,
            (email,),
        )
    except Exception as exc:
        return False, f"Database connection error: {exc}"

    if not record:
        return False, "Reset session expired or invalid. Please verify a new OTP."

    if (
        not record["verified_at"]
        or datetime.now() > record["verified_at"] + timedelta(minutes=RESET_TOKEN_EXPIRE_MINUTES)
    ):
        execute(
            "UPDATE password_reset_otps SET reset_token_hash = NULL WHERE otp_id = %s",
            (record["otp_id"],),
        )
        return False, "Reset session expired. Please request and verify a new OTP."

    if not _verify_secret(reset_token, record["reset_token_hash"]):
        return False, "Invalid reset session. Please verify a new OTP."

    try:
        execute(
            "UPDATE users SET password_hash = %s WHERE user_id = %s",
            (_hash_secret(new_password), record["user_id"]),
        )
        # Invalidate reset token so it cannot be reused.
        execute(
            "UPDATE password_reset_otps SET reset_token_hash = NULL WHERE user_id = %s",
            (record["user_id"],),
        )
        return True, "Password reset successful! You can now sign in with your new password."
    except Exception as exc:
        return False, f"Failed to reset password: {exc}"


# ---------------------------------------------------------------------------
# User Profile Management
# ---------------------------------------------------------------------------
def get_user_by_id(user_id: int) -> dict | None:
    """Fetch safe user profile fields by user_id."""
    if not user_id:
        return None
    try:
        ensure_auth_tables()
        return fetch_one(
            """
            SELECT user_id, full_name, username, email, role, created_at, updated_at
            FROM users
            WHERE user_id = %s
            LIMIT 1
            """,
            (user_id,),
        )
    except Exception:
        return None


def update_user_profile(
    user_id: int,
    full_name: str,
    username: str,
    email: str,
) -> tuple[bool, dict | str]:
    """Update user's full name, username, and email with uniqueness checks."""
    full_name = (full_name or "").strip()
    username = (username or "").strip()
    email = (email or "").strip().lower()

    if not user_id:
        return False, "Invalid user session. Please log in again."
    if len(full_name) < 2:
        return False, "Full name must be at least 2 characters."
    if not USERNAME_REGEX.match(username):
        return False, "Username must be 3-50 chars (letters, numbers, _, ., -)."
    if not is_valid_email(email):
        return False, "Please enter a valid email address."

    try:
        ensure_auth_tables()

        existing_user = fetch_one(
            """
            SELECT user_id FROM users
            WHERE LOWER(username) = LOWER(%s) AND user_id <> %s
            LIMIT 1
            """,
            (username, user_id),
        )
        if existing_user:
            return False, "This username is already taken by another account."

        existing_email = fetch_one(
            """
            SELECT user_id FROM users
            WHERE LOWER(email) = LOWER(%s) AND user_id <> %s
            LIMIT 1
            """,
            (email, user_id),
        )
        if existing_email:
            return False, "This email address is already registered to another account."

        execute(
            """
            UPDATE users
            SET full_name = %s, username = %s, email = %s
            WHERE user_id = %s
            """,
            (full_name, username, email, user_id),
        )

        updated = get_user_by_id(user_id)
        if not updated:
            return False, "Profile updated, but failed to reload user data."
        return True, updated
    except Exception as exc:
        return False, f"Failed to update profile: {exc}"


def change_user_password(
    user_id: int,
    current_password: str,
    new_password: str,
    confirm_password: str,
) -> tuple[bool, str]:
    """Verify current password and update to a new bcrypt-hashed password."""
    if not user_id:
        return False, "Invalid user session. Please log in again."
    if not current_password:
        return False, "Please enter your current password."
    if len(new_password) < MIN_PASSWORD_LENGTH:
        return False, f"New password must be at least {MIN_PASSWORD_LENGTH} characters long."
    if new_password != confirm_password:
        return False, "New passwords do not match."
    if current_password == new_password:
        return False, "New password must be different from your current password."

    try:
        ensure_auth_tables()
        user = fetch_one(
            "SELECT user_id, password_hash FROM users WHERE user_id = %s LIMIT 1",
            (user_id,),
        )
        if not user:
            return False, "User account not found."

        if not _verify_secret(current_password, user["password_hash"]):
            return False, "Current password is incorrect."

        execute(
            "UPDATE users SET password_hash = %s WHERE user_id = %s",
            (_hash_secret(new_password), user_id),
        )
        return True, "Password updated successfully!"
    except Exception as exc:
        return False, f"Failed to update password: {exc}"
