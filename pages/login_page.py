import customtkinter as ctk

from components.auth_layout import (
    AUTH_COLORS,
    AuthLayout,
    hide_banner,
    make_entry,
    make_label,
    make_password_field,
    make_status_banner,
    show_banner,
)
from services.auth_service import authenticate_user
from services.remember_service import (
    clear_credentials,
    load_credentials,
    save_credentials,
)


class LoginPage(ctk.CTkFrame):
    """Redesigned modern split-screen login page for LogiTrack Pro."""

    def __init__(
        self,
        master,
        on_success,
        on_register=None,
        on_forgot=None,
        prefill_user: str | None = None,
        initial_message: str | None = None,
    ):
        super().__init__(master, fg_color=AUTH_COLORS["bg"], corner_radius=0)
        self.on_success = on_success
        self.on_register = on_register
        self.on_forgot = on_forgot

        layout = AuthLayout(self, card_width=430)
        layout.pack(fill="both", expand=True)
        body = layout.card_body

        # Header
        ctk.CTkLabel(
            body,
            text="Welcome Back",
            font=("Segoe UI", 26, "bold"),
            text_color=AUTH_COLORS["text"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            body,
            text="Sign in to access your LogiTrack Pro workspace.",
            font=("Segoe UI", 13),
            text_color=AUTH_COLORS["muted"],
            anchor="w",
        ).pack(anchor="w", pady=(4, 14))

        # Inline status banner
        self.banner = make_status_banner(body)

        # Username / Email
        self.user_label = make_label(body, "Username or Email", pady=(8, 4))
        self.user = make_entry(body, "Enter username or email", width=360)
        self.user.pack(fill="x")
        if prefill_user:
            self.user.insert(0, prefill_user)

        # Password
        make_label(body, "Password", pady=(14, 4))
        _, self.password = make_password_field(body, "Enter your password", width=360)

        # Remember Me + Forgot password link row
        options_row = ctk.CTkFrame(body, fg_color="transparent")
        options_row.pack(fill="x", pady=(10, 16))

        self.remember_var = ctk.BooleanVar(value=False)
        self.remember_chk = ctk.CTkCheckBox(
            options_row,
            text="Remember Me",
            variable=self.remember_var,
            checkbox_width=18,
            checkbox_height=18,
            corner_radius=5,
            fg_color=AUTH_COLORS["blue"],
            hover_color=AUTH_COLORS["blue_hover"],
            text_color=AUTH_COLORS["text"],
            font=("Segoe UI", 12),
        )
        self.remember_chk.pack(side="left")

        ctk.CTkButton(
            options_row,
            text="Forgot Password?",
            height=24,
            fg_color="transparent",
            hover_color="#EDF2F8",
            text_color=AUTH_COLORS["blue"],
            font=("Segoe UI", 12, "bold"),
            command=self._open_forgot,
        ).pack(side="right")

        # Sign In button
        self.login_btn = ctk.CTkButton(
            body,
            text="Sign In",
            height=44,
            corner_radius=9,
            fg_color=AUTH_COLORS["blue"],
            hover_color=AUTH_COLORS["blue_hover"],
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            command=self.login,
        )
        self.login_btn.pack(fill="x")

        # Divider
        div_row = ctk.CTkFrame(body, fg_color="transparent")
        div_row.pack(fill="x", pady=(20, 14))
        ctk.CTkFrame(div_row, height=1, fg_color=AUTH_COLORS["border"]).pack(
            side="left", fill="x", expand=True, pady=1
        )
        ctk.CTkLabel(
            div_row,
            text="OR",
            font=("Segoe UI", 10, "bold"),
            text_color=AUTH_COLORS["muted"],
            padx=10,
        ).pack(side="left")
        ctk.CTkFrame(div_row, height=1, fg_color=AUTH_COLORS["border"]).pack(
            side="left", fill="x", expand=True, pady=1
        )

        # Register link row
        reg_row = ctk.CTkFrame(body, fg_color="transparent")
        reg_row.pack()
        ctk.CTkLabel(
            reg_row,
            text="Don't have an account?",
            font=("Segoe UI", 12),
            text_color=AUTH_COLORS["muted"],
        ).pack(side="left")
        ctk.CTkButton(
            reg_row,
            text="Create Account",
            height=24,
            fg_color="transparent",
            hover_color="#EDF2F8",
            text_color=AUTH_COLORS["blue"],
            font=("Segoe UI", 12, "bold"),
            command=self._open_register,
        ).pack(side="left", padx=(4, 0))

        # Enter key submits login
        self.user.bind("<Return>", lambda _e: self.password.focus_set())
        self.password.bind("<Return>", lambda _e: self.login())

        if initial_message:
            show_banner(self.banner, initial_message, kind="success", before=self.user_label)

        # Auto-fill saved credentials from Windows Credential Manager when not prefilled.
        if not prefill_user:
            saved_user, saved_pw = load_credentials()
            if saved_user and saved_pw:
                self.user.insert(0, saved_user)
                self.password.insert(0, saved_pw)
                self.remember_var.set(True)

    def login(self):
        hide_banner(self.banner)
        identifier = self.user.get().strip()
        password = self.password.get()

        self.login_btn.configure(state="disabled", text="Signing in...")
        self.update_idletasks()

        ok, result = authenticate_user(identifier, password)

        if not self.winfo_exists():
            return
        self.login_btn.configure(state="normal", text="Sign In")

        if ok:
            if self.remember_var.get():
                save_credentials(identifier, password)
            else:
                clear_credentials()
            try:
                self.on_success(result)
            except TypeError:
                self.on_success()
        else:
            show_banner(self.banner, str(result), kind="error", before=self.user_label)

    def _open_register(self):
        if callable(self.on_register):
            self.on_register()

    def _open_forgot(self):
        if callable(self.on_forgot):
            self.on_forgot()
