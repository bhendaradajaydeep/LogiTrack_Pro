import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from config import COLORS


# Navigation keys must match the keys used in pages/app_shell.py.
NAV_ITEMS = [
    ("⌂", "Dashboard", "dashboard"),
    ("▰", "Shipments", "shipments"),
    ("◎", "Tracking", "tracking"),
    ("♙", "Customers", "customers"),
    ("▣", "Fleet", "fleet"),
    ("♟", "Drivers", "drivers"),
    ("▤", "Warehouses", "warehouses"),
    ("✓", "Delivery", "delivery"),
    ("▥", "Analytics", "analytics"),
    ("▤", "Reports", "reports"),
    ("⚙", "Settings", "settings"),
]


class Sidebar(ctk.CTkFrame):
    """
    LogiTrack Pro left navigation sidebar.

    Features:
    - Navy background inspired by the supplied reference screenshot.
    - Round blue truck-style brand mark and centered product name.
    - Compact icon + label navigation buttons.
    - Blue active-page highlight and hover effect.
    - Bottom Logout action.
    """

    NAVY = "#102746"
    NAVY_HOVER = "#1C3B61"
    ACTIVE_BLUE = "#1768D2"
    ACTIVE_HOVER = "#0F58BE"
    TEXT = "#F7FAFF"
    MUTED = "#A9BCD4"
    DIVIDER = "#284362"

    def __init__(self, master, navigate, on_logout=None):
        super().__init__(
            master,
            width=190,
            corner_radius=0,
            fg_color=self.NAVY
        )

        self.navigate_callback = navigate
        self.logout_callback = on_logout
        self.active_key = "dashboard"
        self.nav_buttons = {}

        # Keep the sidebar width fixed when its parent is resized.
        self.pack_propagate(False)
        self.grid_propagate(False)

        self._build_brand()
        self._build_navigation()
        self._build_logout()

        self.set_active("dashboard")

    # -------------------------------------------------------------
    # Brand / logo area
    # -------------------------------------------------------------
    def _build_brand(self):
        brand_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        brand_frame.pack(fill="x", padx=10, pady=(17, 17))

        logo = tk.Canvas(
            brand_frame,
            width=48,
            height=48,
            bg=self.NAVY,
            highlightthickness=0,
            bd=0
        )
        logo.pack(pady=(0, 5))

        # Blue circular mark.
        logo.create_oval(
            3, 3, 45, 45,
            fill="#1673D5",
            outline="#3B91EE",
            width=1
        )

        # Simple white delivery-truck mark drawn with Canvas shapes.
        logo.create_rectangle(
            11, 19, 29, 29,
            fill="#FFFFFF",
            outline="#FFFFFF"
        )
        logo.create_polygon(
            29, 21, 35, 21, 40, 27, 40, 29, 29, 29,
            fill="#FFFFFF",
            outline="#FFFFFF"
        )
        logo.create_rectangle(
            32, 23, 36, 26,
            fill="#1673D5",
            outline="#1673D5"
        )
        logo.create_oval(
            14, 27, 21, 34,
            fill=self.NAVY,
            outline="#FFFFFF",
            width=1
        )
        logo.create_oval(
            31, 27, 38, 34,
            fill=self.NAVY,
            outline="#FFFFFF",
            width=1
        )

        ctk.CTkLabel(
            brand_frame,
            text="LogiTrack Pro",
            text_color=self.TEXT,
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(0, 1))

    # -------------------------------------------------------------
    # Navigation buttons
    # -------------------------------------------------------------
    def _build_navigation(self):
        self.navigation_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        self.navigation_frame.pack(
            fill="x",
            padx=7,
            pady=(0, 5)
        )

        for icon_text, label, key in NAV_ITEMS:
            button = ctk.CTkButton(
                self.navigation_frame,
                text=f"{icon_text}   {label}",
                anchor="w",
                height=33,
                corner_radius=7,
                border_width=0,
                fg_color="transparent",
                hover_color=self.NAVY_HOVER,
                text_color=self.TEXT,
                font=("Segoe UI Symbol", 12, "bold"),
                command=lambda page_key=key: self._select_page(page_key)
            )
            button.pack(fill="x", padx=2, pady=2)
            self.nav_buttons[key] = button

    def _select_page(self, key):
        self.set_active(key)
        self.navigate_callback(key)

    def set_active(self, key):
        """Highlight the current page in the sidebar."""
        self.active_key = key

        for page_key, button in self.nav_buttons.items():
            if page_key == key:
                button.configure(
                    fg_color=self.ACTIVE_BLUE,
                    hover_color=self.ACTIVE_HOVER,
                    text_color="#FFFFFF",
                    font=("Segoe UI Symbol", 12, "bold")
                )
            else:
                button.configure(
                    fg_color="transparent",
                    hover_color=self.NAVY_HOVER,
                    text_color=self.TEXT,
                    font=("Segoe UI Symbol", 12, "normal")
                )

    # -------------------------------------------------------------
    # Logout footer
    # -------------------------------------------------------------
    def _build_logout(self):
        footer = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        footer.pack(side="bottom", fill="x", padx=9, pady=(5, 13))

        separator = ctk.CTkFrame(
            footer,
            height=1,
            fg_color=self.DIVIDER,
            corner_radius=0
        )
        separator.pack(fill="x", padx=3, pady=(0, 8))

        self.logout_button = ctk.CTkButton(
            footer,
            text="↪   Logout",
            anchor="w",
            height=33,
            corner_radius=7,
            border_width=0,
            fg_color="transparent",
            hover_color="#7D2E3A",
            text_color=self.TEXT,
            font=("Segoe UI Symbol", 12),
            command=self._logout
        )
        self.logout_button.pack(fill="x", padx=2)

    def _logout(self):
        confirmed = messagebox.askyesno(
            "Log Out",
            "Are you sure you want to log out?"
        )
        if not confirmed:
            return

        if callable(self.logout_callback):
            self.logout_callback()
        else:
            messagebox.showinfo(
                "Logout",
                "Logout callback is not configured. "
                "Pass on_logout=self.show_login when creating AppShell."
            )
