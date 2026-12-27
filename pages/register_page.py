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
from config import MIN_PASSWORD_LENGTH
from services.auth_service import register_user


class RegisterPage(ctk.CTkFrame):
    """User registration page matching the LogiTrack Pro auth design."""

    def __init__(self, master, on_back_to_login, on_register_success=None):
        super().__init__(master, fg_color=AUTH_COLORS["bg"], corner_radius=0)
        self.on_back_to_login = on_back_to_login
        self.on_register_success = on_register_success

        layout = AuthLayout(self, card_width=440)
        layout.pack(fill="both", expand=True)
        body = layout.card_body

        # Header
        ctk.CTkLabel(
            body,
            text="Create Account",
            font=("Segoe UI", 26, "bold"),
            text_color=AUTH_COLORS["text"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            body,
            text="Register to manage shipments, fleets, and analytics.",
            font=("Segoe UI", 13),
            text_color=AUTH_COLORS["muted"],
            anchor="w",
        ).pack(anchor="w", pady=(4, 10))

        self.banner = make_status_banner(body)

        # Full Name
        self.first_label = make_label(body, "Full Name", pady=(8, 3))
        self.full_name = make_entry(body, "Enter your full name", width=370)
        self.full_name.pack(fill="x")

        # Username
        make_label(body, "Username", pady=(10, 3))
        self.username = make_entry(body, "Choose a username", width=370)
        self.username.pack(fill="x")

        # Email
        make_label(body, "Email Address", pady=(10, 3))
        self.email = make_entry(body, "you@example.com", width=370)
        self.email.pack(fill="x")

        # Password
        make_label(body, "Password", pady=(10, 3))
        _, self.password = make_password_field(body, f"Minimum {MIN_PASSWORD_LENGTH} characters", width=370)

        # Confirm Password
        make_label(body, "Confirm Password", pady=(10, 3))
        _, self.confirm_password = make_password_field(body, "Re-enter your password", width=370)

        # Submit Button
        self.register_btn = ctk.CTkButton(
            body,
            text="Create Account",
            height=44,
            corner_radius=9,
            fg_color=AUTH_COLORS["blue"],
            hover_color=AUTH_COLORS["blue_hover"],
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            command=self.register,
        )
        self.register_btn.pack(fill="x", pady=(18, 14))

        # Back to Sign In link
        link_row = ctk.CTkFrame(body, fg_color="transparent")
        link_row.pack()
        ctk.CTkLabel(
            link_row,
            text="Already have an account?",
            font=("Segoe UI", 12),
            text_color=AUTH_COLORS["muted"],
        ).pack(side="left")
        ctk.CTkButton(
            link_row,
            text="Sign In",
            height=24,
            fg_color="transparent",
            hover_color="#EDF2F8",
            text_color=AUTH_COLORS["blue"],
            font=("Segoe UI", 12, "bold"),
            command=self._go_login,
        ).pack(side="left", padx=(4, 0))

        # Keyboard navigation
        self.full_name.bind("<Return>", lambda _e: self.username.focus_set())
        self.username.bind("<Return>", lambda _e: self.email.focus_set())
        self.email.bind("<Return>", lambda _e: self.password.focus_set())
        self.password.bind("<Return>", lambda _e: self.confirm_password.focus_set())
        self.confirm_password.bind("<Return>", lambda _e: self.register())

    def register(self):
        hide_banner(self.banner)
        full_name = self.full_name.get().strip()
        username = self.username.get().strip()
        email = self.email.get().strip()
        password = self.password.get()
        confirm = self.confirm_password.get()

        self.register_btn.configure(state="disabled", text="Creating account...")
        self.update_idletasks()

        ok, message = register_user(full_name, username, email, password, confirm)

        if not self.winfo_exists():
            return
        self.register_btn.configure(state="normal", text="Create Account")

        if ok:
            if callable(self.on_register_success):
                self.on_register_success(username, message)
            else:
                show_banner(self.banner, message, kind="success", before=self.first_label)
                self.after(900, self._go_login)
        else:
            show_banner(self.banner, message, kind="error", before=self.first_label)

    def _go_login(self):
        if callable(self.on_back_to_login):
            self.on_back_to_login()
