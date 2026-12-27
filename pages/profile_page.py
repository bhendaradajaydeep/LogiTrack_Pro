import customtkinter as ctk

from components.auth_layout import (
    AUTH_COLORS,
    hide_banner,
    make_entry,
    make_label,
    make_password_field,
    make_status_banner,
    show_banner,
)
from config import COLORS, MIN_PASSWORD_LENGTH
from services.auth_service import (
    change_user_password,
    get_user_by_id,
    update_user_profile,
)


def _initials(name: str) -> str:
    parts = [p for p in (name or "U").strip().split() if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return parts[0][:2].upper() if parts else "U"


class Page(ctk.CTkScrollableFrame):
    """User Profile page allowing edits to personal info and password."""

    def __init__(self, master, current_user=None, on_profile_updated=None):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.on_profile_updated = on_profile_updated
        self.current_user = dict(current_user or {})

        # Load latest data from MySQL if we have a user_id.
        user_id = self.current_user.get("user_id")
        if user_id:
            fresh = get_user_by_id(user_id)
            if fresh:
                self.current_user = fresh

        self._build_summary_card()
        self._build_forms_grid()

    # ------------------------------------------------------------------
    # Top Profile Summary Card
    # ------------------------------------------------------------------
    def _build_summary_card(self):
        card = ctk.CTkFrame(
            self,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
        )
        card.pack(fill="x", padx=22, pady=(8, 16))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=20)

        full_name = self.current_user.get("full_name") or self.current_user.get("username") or "User"
        email = self.current_user.get("email") or "Not set"
        role = (self.current_user.get("role") or "user").capitalize()
        created_at = self.current_user.get("created_at")
        joined_text = f"Member since {created_at.strftime('%d %b %Y')}" if created_at else "Active Account"

        # Circular Avatar with initials
        self.avatar = ctk.CTkFrame(
            inner,
            width=64,
            height=64,
            corner_radius=32,
            fg_color=COLORS["blue"],
        )
        self.avatar.pack(side="left", padx=(0, 18))
        self.avatar.pack_propagate(False)
        self.avatar_label = ctk.CTkLabel(
            self.avatar,
            text=_initials(full_name),
            font=("Segoe UI", 22, "bold"),
            text_color="#FFFFFF",
        )
        self.avatar_label.pack(expand=True)

        info_col = ctk.CTkFrame(inner, fg_color="transparent")
        info_col.pack(side="left", fill="x", expand=True)

        name_row = ctk.CTkFrame(info_col, fg_color="transparent")
        name_row.pack(anchor="w")

        self.summary_name = ctk.CTkLabel(
            name_row,
            text=full_name,
            font=("Segoe UI", 20, "bold"),
            text_color=COLORS["text"],
        )
        self.summary_name.pack(side="left")

        ctk.CTkLabel(
            name_row,
            text=f"  {role}  ",
            font=("Segoe UI", 11, "bold"),
            fg_color="#E8F0FE",
            text_color=COLORS["blue"],
            corner_radius=6,
            height=22,
        ).pack(side="left", padx=(10, 0))

        self.summary_email = ctk.CTkLabel(
            info_col,
            text=f"{email}   •   {joined_text}",
            font=("Segoe UI", 12),
            text_color=COLORS["muted"],
        )
        self.summary_email.pack(anchor="w", pady=(4, 0))

    # ------------------------------------------------------------------
    # Two-Column Forms Grid: Profile Info + Change Password
    # ------------------------------------------------------------------
    def _build_forms_grid(self):
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=22, pady=(0, 22))
        grid.grid_columnconfigure(0, weight=1, uniform="profile_cols")
        grid.grid_columnconfigure(1, weight=1, uniform="profile_cols")

        self._build_profile_form(grid)
        self._build_password_form(grid)

    def _build_profile_form(self, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
        )
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=26, pady=24)

        ctk.CTkLabel(
            body,
            text="Profile Information",
            font=("Segoe UI", 18, "bold"),
            text_color=COLORS["text"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            body,
            text="Update your full name, username, and email address.",
            font=("Segoe UI", 12),
            text_color=COLORS["muted"],
            anchor="w",
        ).pack(anchor="w", pady=(2, 10))

        self.profile_banner = make_status_banner(body)

        self.name_label = make_label(body, "Full Name", pady=(8, 4))
        self.full_name_entry = make_entry(body, "Enter your full name", width=340)
        self.full_name_entry.pack(fill="x")
        self.full_name_entry.insert(0, self.current_user.get("full_name", ""))

        make_label(body, "Username", pady=(12, 4))
        self.username_entry = make_entry(body, "Enter your username", width=340)
        self.username_entry.pack(fill="x")
        self.username_entry.insert(0, self.current_user.get("username", ""))

        make_label(body, "Email Address", pady=(12, 4))
        self.email_entry = make_entry(body, "you@example.com", width=340)
        self.email_entry.pack(fill="x")
        self.email_entry.insert(0, self.current_user.get("email", ""))

        self.save_profile_btn = ctk.CTkButton(
            body,
            text="Save Profile Changes",
            height=42,
            corner_radius=9,
            fg_color=AUTH_COLORS["blue"],
            hover_color=AUTH_COLORS["blue_hover"],
            text_color="#FFFFFF",
            font=("Segoe UI", 13, "bold"),
            command=self._handle_save_profile,
        )
        self.save_profile_btn.pack(fill="x", pady=(22, 4))

    def _build_password_form(self, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
        )
        card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=26, pady=24)

        ctk.CTkLabel(
            body,
            text="Change Password",
            font=("Segoe UI", 18, "bold"),
            text_color=COLORS["text"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            body,
            text=f"Use a strong password (minimum {MIN_PASSWORD_LENGTH} characters).",
            font=("Segoe UI", 12),
            text_color=COLORS["muted"],
            anchor="w",
        ).pack(anchor="w", pady=(2, 10))

        self.password_banner = make_status_banner(body)

        self.cur_pw_label = make_label(body, "Current Password", pady=(8, 4))
        _, self.current_pw_entry = make_password_field(body, "Enter current password", width=340)

        make_label(body, "New Password", pady=(12, 4))
        _, self.new_pw_entry = make_password_field(
            body,
            f"Minimum {MIN_PASSWORD_LENGTH} characters",
            width=340,
        )

        make_label(body, "Confirm New Password", pady=(12, 4))
        _, self.confirm_pw_entry = make_password_field(body, "Re-enter new password", width=340)

        self.save_password_btn = ctk.CTkButton(
            body,
            text="Update Password",
            height=42,
            corner_radius=9,
            fg_color=COLORS["navy"],
            hover_color="#1C3B61",
            text_color="#FFFFFF",
            font=("Segoe UI", 13, "bold"),
            command=self._handle_change_password,
        )
        self.save_password_btn.pack(fill="x", pady=(22, 4))

    # ------------------------------------------------------------------
    # Handlers
    # ------------------------------------------------------------------
    def _handle_save_profile(self):
        hide_banner(self.profile_banner)
        user_id = self.current_user.get("user_id")
        full_name = self.full_name_entry.get().strip()
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()

        self.save_profile_btn.configure(state="disabled", text="Saving...")
        self.update_idletasks()

        ok, result = update_user_profile(user_id, full_name, username, email)

        if not self.winfo_exists():
            return
        self.save_profile_btn.configure(state="normal", text="Save Profile Changes")

        if ok and isinstance(result, dict):
            self.current_user = result
            new_name = result.get("full_name") or result.get("username") or "User"
            created_at = result.get("created_at")
            joined_text = f"Member since {created_at.strftime('%d %b %Y')}" if created_at else "Active Account"

            self.avatar_label.configure(text=_initials(new_name))
            self.summary_name.configure(text=new_name)
            self.summary_email.configure(text=f"{result.get('email', '')}   •   {joined_text}")

            show_banner(
                self.profile_banner,
                "Profile updated successfully!",
                kind="success",
                before=self.name_label,
            )
            if callable(self.on_profile_updated):
                self.on_profile_updated(result)
        else:
            show_banner(self.profile_banner, str(result), kind="error", before=self.name_label)

    def _handle_change_password(self):
        hide_banner(self.password_banner)
        user_id = self.current_user.get("user_id")
        cur_pw = self.current_pw_entry.get()
        new_pw = self.new_pw_entry.get()
        confirm_pw = self.confirm_pw_entry.get()

        self.save_password_btn.configure(state="disabled", text="Updating...")
        self.update_idletasks()

        ok, msg = change_user_password(user_id, cur_pw, new_pw, confirm_pw)

        if not self.winfo_exists():
            return
        self.save_password_btn.configure(state="normal", text="Update Password")

        if ok:
            self.current_pw_entry.delete(0, "end")
            self.new_pw_entry.delete(0, "end")
            self.confirm_pw_entry.delete(0, "end")
            show_banner(self.password_banner, msg, kind="success", before=self.cur_pw_label)
        else:
            show_banner(self.password_banner, msg, kind="error", before=self.cur_pw_label)
