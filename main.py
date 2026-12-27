import customtkinter as ctk

from config import APP_NAME
from pages.app_shell import AppShell
from pages.forgot_password_page import ForgotPasswordPage
from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from services.auth_service import ensure_auth_tables


class LogiTrackApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_NAME)
        self.geometry("1440x900")
        self.minsize(1100, 700)
        self.current_user = None

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # Initialize authentication tables and default admin user if MySQL is available.
        try:
            ensure_auth_tables()
        except Exception:
            pass

        self.show_login()

    def _clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self, prefill_user: str | None = None, message: str | None = None):
        self._clear_window()
        self.current_user = None

        login_page = LoginPage(
            self,
            on_success=self.show_app,
            on_register=self.show_register,
            on_forgot=self.show_forgot_password,
            prefill_user=prefill_user,
            initial_message=message,
        )
        login_page.pack(fill="both", expand=True)

    def show_register(self):
        self._clear_window()

        register_page = RegisterPage(
            self,
            on_back_to_login=self.show_login,
            on_register_success=lambda username, msg: self.show_login(
                prefill_user=username,
                message=msg,
            ),
        )
        register_page.pack(fill="both", expand=True)

    def show_forgot_password(self):
        self._clear_window()

        forgot_page = ForgotPasswordPage(
            self,
            on_back_to_login=self.show_login,
            on_reset_success=lambda email, msg: self.show_login(
                prefill_user=email,
                message=msg,
            ),
        )
        forgot_page.pack(fill="both", expand=True)

    def show_app(self, user: dict | None = None):
        self._clear_window()
        self.current_user = user

        AppShell(
            self,
            on_logout=self.show_login,
            current_user=user,
        )


if __name__ == "__main__":
    app = LogiTrackApp()
    app.mainloop()
