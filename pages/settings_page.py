from tkinter import messagebox

import customtkinter as ctk

from config import COLORS, DB_CONFIG
from database.connection import test_connection

BLUE = "#1A64E8"
BLUE_HOVER = "#1456B8"
GREEN = "#18A957"
RED = "#D9383A"
INK = "#141F33"
MUTED = "#6B7A90"
BORDER = "#E3EAF4"
WHITE = "#FFFFFF"
BG = COLORS.get("bg", "#F3F6FB")


class Page(ctk.CTkFrame):
    """Modern Database Settings page matching the reference screen (read-only .env values)."""

    def __init__(self, master):
        super().__init__(master, fg_color=BG, corner_radius=0)

        card = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER,
        )
        card.pack(fill="both", expand=True, padx=20, pady=(12, 18))

        card.grid_columnconfigure(0, weight=58, uniform="set")
        card.grid_columnconfigure(1, weight=42, uniform="set")
        card.grid_rowconfigure(0, weight=1)

        # Left column: Database info fields (loaded securely from config/DB_CONFIG)
        left = ctk.CTkFrame(card, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(34, 24), pady=28)

        ctk.CTkLabel(
            left,
            text="Database Settings",
            font=("Segoe UI", 22, "bold"),
            text_color=INK,
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text="Connection values are loaded securely from your environment config.",
            font=("Segoe UI", 12),
            text_color=MUTED,
            anchor="w",
        ).pack(anchor="w", pady=(4, 22))

        fields = [
            ("MySQL Host", str(DB_CONFIG.get("host", "localhost"))),
            ("Port", str(DB_CONFIG.get("port", 3306))),
            ("Username", str(DB_CONFIG.get("user", "root"))),
            ("Password", "••••••••••••"),
            ("Database", str(DB_CONFIG.get("database", "logistics_db"))),
        ]

        for label, value in fields:
            row = ctk.CTkFrame(left, fg_color="transparent")
            row.pack(fill="x", pady=8)

            ctk.CTkLabel(
                row,
                text=f"{label}:",
                width=125,
                anchor="w",
                font=("Segoe UI", 13, "bold"),
                text_color=INK,
            ).pack(side="left")

            ent = ctk.CTkEntry(
                row,
                height=40,
                corner_radius=9,
                border_width=1,
                border_color=BORDER,
                fg_color="#F8FAFD",
                text_color=INK,
                font=("Segoe UI", 13),
            )
            ent.insert(0, value)
            ent.configure(state="readonly")
            ent.pack(side="left", fill="x", expand=True)

        btn_row = ctk.CTkFrame(left, fg_color="transparent")
        btn_row.pack(anchor="w", pady=(26, 0))

        ctk.CTkButton(
            btn_row,
            text="✓  Test Connection",
            height=42,
            width=175,
            corner_radius=9,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            font=("Segoe UI", 13, "bold"),
            command=self.test,
        ).pack(side="left")

        # Right column: MySQL status card
        right = ctk.CTkFrame(
            card,
            fg_color="#F8FAFD",
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 34), pady=28)

        center = ctk.CTkFrame(right, fg_color="transparent")
        center.pack(expand=True)

        ctk.CTkLabel(center, text="🗄", font=("Segoe UI Emoji", 52)).pack(pady=(0, 8))
        ctk.CTkLabel(
            center,
            text="MySQL",
            font=("Segoe UI", 34, "bold"),
            text_color="#005E86",
        ).pack(pady=(0, 18))

        self.status_badge = ctk.CTkFrame(
            center,
            fg_color="#E7F8EE",
            corner_radius=12,
            border_width=1,
            border_color="#BCE8CE",
        )
        self.status_badge.pack(padx=24, pady=6)

        self.status_label = ctk.CTkLabel(
            self.status_badge,
            text="Checking connection...",
            text_color="#15803D",
            font=("Segoe UI", 14, "bold"),
            padx=20,
            pady=14,
        )
        self.status_label.pack()

        self.after(150, lambda: self.test(silent=True))

    def test(self, silent=False):
        try:
            db_name = test_connection()
            self.status_badge.configure(fg_color="#E7F8EE", border_color="#BCE8CE")
            self.status_label.configure(
                text=f"✓  Connected Successfully!\nDatabase: {db_name}",
                text_color="#15803D",
            )
            if not silent:
                messagebox.showinfo("Connected", f"Connected to database: {db_name}")
        except Exception as exc:
            self.status_badge.configure(fg_color="#FDECEC", border_color="#F5C2C7")
            self.status_label.configure(
                text="✕  Connection Failed\nCheck MySQL service",
                text_color=RED,
            )
            if not silent:
                messagebox.showerror("Connection failed", str(exc))
