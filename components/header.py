import customtkinter as ctk

from config import COLORS


class Header(ctk.CTkFrame):
    def __init__(self, master, title, user_name="Jay Patel", on_profile_click=None):
        super().__init__(master, fg_color="transparent")
        self.on_profile_click = on_profile_click

        ctk.CTkLabel(
            self,
            text=title,
            font=("Segoe UI", 23, "bold"),
            text_color=COLORS["text"],
        ).pack(side="left", padx=4, pady=12)

        self.profile_btn = ctk.CTkButton(
            self,
            text=f"●  {user_name}  ▾",
            height=34,
            corner_radius=17,
            fg_color="transparent",
            hover_color="#E4ECF7",
            text_color=COLORS["text"],
            font=("Segoe UI", 12, "bold"),
            cursor="hand2",
            command=self._open_profile,
        )
        self.profile_btn.pack(side="right", padx=12, pady=10)

    def _open_profile(self):
        if callable(self.on_profile_click):
            self.on_profile_click()

    def set_user_name(self, user_name: str):
        self.profile_btn.configure(text=f"●  {user_name}  ▾")
