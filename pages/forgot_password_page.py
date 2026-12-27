import threading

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
from config import MIN_PASSWORD_LENGTH, OTP_EXPIRE_MINUTES, OTP_RESEND_COOLDOWN_SECONDS
from services.auth_service import (
    request_password_reset_otp,
    reset_password_with_token,
    verify_reset_otp,
)


class ForgotPasswordPage(ctk.CTkFrame):
    """Three-step Forgot Password flow using Gmail SSL OTP verification."""

    def __init__(self, master, on_back_to_login, on_reset_success=None):
        super().__init__(master, fg_color=AUTH_COLORS["bg"], corner_radius=0)
        self.on_back_to_login = on_back_to_login
        self.on_reset_success = on_reset_success

        self.current_step = 1
        self.reset_email = ""
        self.reset_token = None
        self._cooldown_left = 0
        self._cooldown_job = None
        self._expiry_left = 0
        self._expiry_job = None

        layout = AuthLayout(self, card_width=440)
        layout.pack(fill="both", expand=True)
        self.body = layout.card_body

        # Step indicator row
        self.step_bar = ctk.CTkFrame(self.body, fg_color="transparent")
        self.step_bar.pack(fill="x", pady=(0, 18))
        self.step_pills = {}
        steps = [(1, "1. Email"), (2, "2. OTP"), (3, "3. Password")]
        for idx, (num, label) in enumerate(steps):
            pill = ctk.CTkLabel(
                self.step_bar,
                text=label,
                font=("Segoe UI", 11, "bold"),
                corner_radius=8,
                height=28,
            )
            pill.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 6, 0))
            self.step_pills[num] = pill

        # Dynamic step container
        self.content = ctk.CTkFrame(self.body, fg_color="transparent")
        self.content.pack(fill="both", expand=True)

        self._render_step(1)

    def _update_step_bar(self, step: int):
        for num, pill in self.step_pills.items():
            if num == step:
                pill.configure(fg_color=AUTH_COLORS["blue"], text_color="#FFFFFF")
            elif num < step:
                pill.configure(fg_color=AUTH_COLORS["green_bg"], text_color=AUTH_COLORS["green"])
            else:
                pill.configure(fg_color="#EDF2F8", text_color=AUTH_COLORS["muted"])

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def _cancel_timers(self):
        for attr in ("_cooldown_job", "_expiry_job"):
            job = getattr(self, attr, None)
            if job is not None:
                try:
                    self.after_cancel(job)
                except Exception:
                    pass
                setattr(self, attr, None)

    def _render_step(self, step: int, message: str | None = None, kind: str = "success"):
        self.current_step = step
        self._update_step_bar(step)
        self._clear_content()

        if step == 1:
            self._build_email_step(message, kind)
        elif step == 2:
            self._build_otp_step(message, kind)
        elif step == 3:
            self._build_password_step(message, kind)

    # ------------------------------------------------------------------
    # Step 1: Enter registered email & send OTP
    # ------------------------------------------------------------------
    def _build_email_step(self, message=None, kind="error"):
        ctk.CTkLabel(
            self.content,
            text="Forgot Password",
            font=("Segoe UI", 25, "bold"),
            text_color=AUTH_COLORS["text"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.content,
            text=(
                "Enter your registered email address and we will send a "
                f"6-digit OTP valid for {OTP_EXPIRE_MINUTES} minutes."
            ),
            font=("Segoe UI", 12),
            text_color=AUTH_COLORS["muted"],
            wraplength=360,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(5, 14))

        self.banner = make_status_banner(self.content)
        self.email_label = make_label(self.content, "Registered Email Address", pady=(6, 4))
        self.email_entry = make_entry(self.content, "you@example.com", width=370)
        self.email_entry.pack(fill="x")
        if self.reset_email:
            self.email_entry.insert(0, self.reset_email)

        self.send_btn = ctk.CTkButton(
            self.content,
            text="Send OTP to Email",
            height=44,
            corner_radius=9,
            fg_color=AUTH_COLORS["blue"],
            hover_color=AUTH_COLORS["blue_hover"],
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            command=self._handle_send_otp,
        )
        self.send_btn.pack(fill="x", pady=(20, 14))

        self._add_back_to_login(self.content)
        self.email_entry.bind("<Return>", lambda _e: self._handle_send_otp())

        if message:
            show_banner(self.banner, message, kind=kind, before=self.email_label)

    def _handle_send_otp(self):
        hide_banner(self.banner)
        email = self.email_entry.get().strip().lower()
        if not email:
            show_banner(
                self.banner,
                "Please enter your email address.",
                kind="error",
                before=self.email_label,
            )
            return

        self.reset_email = email
        self.send_btn.configure(state="disabled", text="Sending OTP...")

        def worker():
            ok, msg = request_password_reset_otp(email)
            if self.winfo_exists():
                self.after(0, lambda: self._on_otp_sent(ok, msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_otp_sent(self, ok: bool, msg: str):
        if not self.winfo_exists():
            return
        if ok:
            self._render_step(2, message=msg, kind="success")
            self._start_resend_cooldown()
            self._start_expiry_countdown()
        else:
            if hasattr(self, "send_btn") and self.send_btn.winfo_exists():
                self.send_btn.configure(state="normal", text="Send OTP to Email")
            show_banner(self.banner, msg, kind="error", before=self.email_label)

    # ------------------------------------------------------------------
    # Step 2: Enter & verify 6-digit OTP with live expiry countdown
    # ------------------------------------------------------------------
    def _build_otp_step(self, message=None, kind="success"):
        ctk.CTkLabel(
            self.content,
            text="Verify OTP",
            font=("Segoe UI", 25, "bold"),
            text_color=AUTH_COLORS["text"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.content,
            text=f"Enter the 6-digit code sent to:\n{self.reset_email}",
            font=("Segoe UI", 12),
            text_color=AUTH_COLORS["muted"],
            wraplength=360,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(5, 10))

        self.banner = make_status_banner(self.content)
        self.otp_label = make_label(self.content, "6-Digit OTP Code", pady=(6, 4))

        self.otp_entry = ctk.CTkEntry(
            self.content,
            placeholder_text="000000",
            height=48,
            corner_radius=9,
            border_width=1,
            border_color=AUTH_COLORS["border"],
            fg_color=AUTH_COLORS["input_bg"],
            text_color=AUTH_COLORS["text"],
            font=("Segoe UI", 20, "bold"),
            justify="center",
        )
        self.otp_entry.pack(fill="x")

        # Live OTP expiry countdown
        self.expiry_label = ctk.CTkLabel(
            self.content,
            text=f"OTP expires in {OTP_EXPIRE_MINUTES:02d}:00",
            font=("Segoe UI", 12, "bold"),
            text_color=AUTH_COLORS["blue"],
            anchor="center",
        )
        self.expiry_label.pack(pady=(8, 0))

        self.verify_btn = ctk.CTkButton(
            self.content,
            text="Verify OTP",
            height=44,
            corner_radius=9,
            fg_color=AUTH_COLORS["blue"],
            hover_color=AUTH_COLORS["blue_hover"],
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            command=self._handle_verify_otp,
        )
        self.verify_btn.pack(fill="x", pady=(14, 10))

        # Resend & change email actions
        action_row = ctk.CTkFrame(self.content, fg_color="transparent")
        action_row.pack(fill="x", pady=(2, 10))

        ctk.CTkButton(
            action_row,
            text="Change Email",
            height=26,
            fg_color="transparent",
            hover_color="#EDF2F8",
            text_color=AUTH_COLORS["muted"],
            font=("Segoe UI", 12),
            command=lambda: (self._cancel_timers(), self._render_step(1)),
        ).pack(side="left")

        self.resend_btn = ctk.CTkButton(
            action_row,
            text="Resend OTP",
            height=26,
            fg_color="transparent",
            hover_color="#EDF2F8",
            text_color=AUTH_COLORS["blue"],
            font=("Segoe UI", 12, "bold"),
            command=self._handle_resend_otp,
        )
        self.resend_btn.pack(side="right")

        self._add_back_to_login(self.content)
        self.otp_entry.bind("<Return>", lambda _e: self._handle_verify_otp())
        self.otp_entry.focus_set()

        if message:
            show_banner(self.banner, message, kind=kind, before=self.otp_label)

    def _start_resend_cooldown(self):
        if self._cooldown_job is not None:
            try:
                self.after_cancel(self._cooldown_job)
            except Exception:
                pass
            self._cooldown_job = None
        self._cooldown_left = OTP_RESEND_COOLDOWN_SECONDS
        self._tick_cooldown()

    def _tick_cooldown(self):
        if not self.winfo_exists() or self.current_step != 2:
            return
        if not hasattr(self, "resend_btn") or not self.resend_btn.winfo_exists():
            return
        if self._cooldown_left > 0:
            self.resend_btn.configure(
                state="disabled",
                text=f"Resend in {self._cooldown_left}s",
            )
            self._cooldown_left -= 1
            self._cooldown_job = self.after(1000, self._tick_cooldown)
        else:
            self.resend_btn.configure(state="normal", text="Resend OTP")
            self._cooldown_job = None

    def _start_expiry_countdown(self):
        if self._expiry_job is not None:
            try:
                self.after_cancel(self._expiry_job)
            except Exception:
                pass
            self._expiry_job = None
        self._expiry_left = OTP_EXPIRE_MINUTES * 60
        self._tick_expiry()

    def _tick_expiry(self):
        if not self.winfo_exists() or self.current_step != 2:
            return
        if not hasattr(self, "expiry_label") or not self.expiry_label.winfo_exists():
            return
        if self._expiry_left > 0:
            mins, secs = divmod(self._expiry_left, 60)
            color = AUTH_COLORS["red"] if self._expiry_left <= 60 else AUTH_COLORS["blue"]
            self.expiry_label.configure(
                text=f"OTP expires in {mins:02d}:{secs:02d}",
                text_color=color,
            )
            self._expiry_left -= 1
            self._expiry_job = self.after(1000, self._tick_expiry)
        else:
            self.expiry_label.configure(
                text="OTP expired. Please request a new OTP.",
                text_color=AUTH_COLORS["red"],
            )
            self._expiry_job = None

    def _handle_resend_otp(self):
        hide_banner(self.banner)
        self.resend_btn.configure(state="disabled", text="Sending...")

        def worker():
            ok, msg = request_password_reset_otp(self.reset_email)
            if self.winfo_exists():
                self.after(0, lambda: self._on_resend_done(ok, msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_resend_done(self, ok: bool, msg: str):
        if not self.winfo_exists() or self.current_step != 2:
            return
        show_banner(self.banner, msg, kind="success" if ok else "error", before=self.otp_label)
        if ok:
            self._start_resend_cooldown()
            self._start_expiry_countdown()
        else:
            self.resend_btn.configure(state="normal", text="Resend OTP")

    def _handle_verify_otp(self):
        hide_banner(self.banner)
        otp = self.otp_entry.get().strip()
        self.verify_btn.configure(state="disabled", text="Verifying...")
        self.update_idletasks()

        ok, msg, reset_token = verify_reset_otp(self.reset_email, otp)

        if not self.winfo_exists():
            return
        self.verify_btn.configure(state="normal", text="Verify OTP")

        if ok and reset_token:
            self._cancel_timers()
            self.reset_token = reset_token
            self._render_step(3, message=msg, kind="success")
        else:
            show_banner(self.banner, msg, kind="error", before=self.otp_label)

    # ------------------------------------------------------------------
    # Step 3: Set new password (requires valid post-OTP reset_token)
    # ------------------------------------------------------------------
    def _build_password_step(self, message=None, kind="success"):
        ctk.CTkLabel(
            self.content,
            text="Set New Password",
            font=("Segoe UI", 25, "bold"),
            text_color=AUTH_COLORS["text"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.content,
            text=f"Create a strong password (minimum {MIN_PASSWORD_LENGTH} characters).",
            font=("Segoe UI", 12),
            text_color=AUTH_COLORS["muted"],
            anchor="w",
        ).pack(anchor="w", pady=(5, 12))

        self.banner = make_status_banner(self.content)

        self.pw_label = make_label(self.content, "New Password", pady=(6, 4))
        _, self.new_password = make_password_field(
            self.content,
            f"Minimum {MIN_PASSWORD_LENGTH} characters",
            width=370,
        )

        make_label(self.content, "Confirm New Password", pady=(12, 4))
        _, self.confirm_password = make_password_field(
            self.content,
            "Re-enter new password",
            width=370,
        )

        self.reset_btn = ctk.CTkButton(
            self.content,
            text="Reset Password",
            height=44,
            corner_radius=9,
            fg_color=AUTH_COLORS["blue"],
            hover_color=AUTH_COLORS["blue_hover"],
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            command=self._handle_reset_password,
        )
        self.reset_btn.pack(fill="x", pady=(20, 14))

        self._add_back_to_login(self.content)
        self.new_password.bind("<Return>", lambda _e: self.confirm_password.focus_set())
        self.confirm_password.bind("<Return>", lambda _e: self._handle_reset_password())

        if message:
            show_banner(self.banner, message, kind=kind, before=self.pw_label)

    def _handle_reset_password(self):
        hide_banner(self.banner)
        new_pw = self.new_password.get()
        confirm_pw = self.confirm_password.get()

        self.reset_btn.configure(state="disabled", text="Updating password...")
        self.update_idletasks()

        ok, msg = reset_password_with_token(self.reset_email, self.reset_token, new_pw, confirm_pw)

        if not self.winfo_exists():
            return
        self.reset_btn.configure(state="normal", text="Reset Password")

        if ok:
            self.reset_token = None
            if callable(self.on_reset_success):
                self.on_reset_success(self.reset_email, msg)
            else:
                show_banner(self.banner, msg, kind="success", before=self.pw_label)
                self.after(900, self._go_login)
        else:
            show_banner(self.banner, msg, kind="error", before=self.pw_label)

    # ------------------------------------------------------------------
    # Shared back link
    # ------------------------------------------------------------------
    def _add_back_to_login(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack()
        ctk.CTkButton(
            row,
            text="← Back to Sign In",
            height=26,
            fg_color="transparent",
            hover_color="#EDF2F8",
            text_color=AUTH_COLORS["blue"],
            font=("Segoe UI", 12, "bold"),
            command=self._go_login,
        ).pack()

    def _go_login(self):
        self._cancel_timers()
        self.reset_token = None
        if callable(self.on_back_to_login):
            self.on_back_to_login()
