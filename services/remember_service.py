import keyring
from keyring.errors import PasswordDeleteError

SERVICE_NAME = "LogiTrackPro"
LAST_USER_KEY = "__last_username__"


def save_credentials(identifier: str, password: str) -> bool:
    """Securely store login credentials in the OS credential vault (Windows Credential Manager)."""
    identifier = (identifier or "").strip()
    if not identifier or not password:
        return False
    try:
        previous_user = keyring.get_password(SERVICE_NAME, LAST_USER_KEY)
        if previous_user and previous_user != identifier:
            try:
                keyring.delete_password(SERVICE_NAME, previous_user)
            except PasswordDeleteError:
                pass
        keyring.set_password(SERVICE_NAME, LAST_USER_KEY, identifier)
        keyring.set_password(SERVICE_NAME, identifier, password)
        return True
    except Exception:
        return False


def load_credentials() -> tuple[str, str]:
    """Load saved (identifier, password) from the OS credential vault, or ('', '')."""
    try:
        identifier = keyring.get_password(SERVICE_NAME, LAST_USER_KEY)
        if not identifier:
            return "", ""
        password = keyring.get_password(SERVICE_NAME, identifier)
        if password is None:
            return "", ""
        return identifier, password
    except Exception:
        return "", ""


def clear_credentials() -> None:
    """Remove any saved credentials from the OS credential vault."""
    try:
        identifier = keyring.get_password(SERVICE_NAME, LAST_USER_KEY)
        if identifier:
            try:
                keyring.delete_password(SERVICE_NAME, identifier)
            except PasswordDeleteError:
                pass
        try:
            keyring.delete_password(SERVICE_NAME, LAST_USER_KEY)
        except PasswordDeleteError:
            pass
    except Exception:
        pass
