import tkinter as tk

import customtkinter as ctk

from config import COLORS

AUTH_COLORS = {
    "navy": COLORS["navy"],
    "navy_soft": "#173459",
    "navy_line": "#234670",
    "blue": COLORS["blue"],
    "blue_hover": "#0F469A",
    "accent": "#1E88E5",
    "bg": COLORS["bg"],
    "surface": COLORS["surface"],
    "text": COLORS["text"],
    "muted": COLORS["muted"],
    "border": COLORS["border"],
    "input_bg": "#F8FAFD",
    "green": COLORS["green"],
    "green_bg": "#E9F8F2",
    "red": COLORS["red"],
    "red_bg": "#FDEEEE",
}


class AuthLayout(ctk.CTkFrame):
    """Shared split-screen layout for Login, Registration, and Forgot Password."""

    def __init__(self, master, card_width: int = 430):
        super().__init__(master, fg_color=AUTH_COLORS["bg"], corner_radius=0)

        self.grid_columnconfigure(0, weight=45, uniform="auth_cols")
        self.grid_columnconfigure(1, weight=55, uniform="auth_cols")
        self.grid_rowconfigure(0, weight=1)

        # Left Brand Panel
        self.left_panel = ctk.CTkFrame(
            self,
            fg_color=AUTH_COLORS["navy"],
            corner_radius=0,
        )
        self.left_panel.grid(row=0, column=0, sticky="nsew")
        self._build_brand_panel()

        # Right Form Area with centered card
        self.right_panel = ctk.CTkFrame(
            self,
            fg_color=AUTH_COLORS["bg"],
            corner_radius=0,
        )
        self.right_panel.grid(row=0, column=1, sticky="nsew")
        self.right_panel.grid_rowconfigure(0, weight=1)
        self.right_panel.grid_rowconfigure(2, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        self.card = ctk.CTkFrame(
            self.right_panel,
            width=card_width,
            fg_color=AUTH_COLORS["surface"],
            corner_radius=16,
            border_width=1,
            border_color=AUTH_COLORS["border"],
        )
        self.card.grid(row=1, column=0, padx=32, pady=24)

        self.card_body = ctk.CTkFrame(self.card, fg_color="transparent")
        self.card_body.pack(fill="both", expand=True, padx=34, pady=30)

    def _build_brand_panel(self):
        self.left_panel.grid_rowconfigure(0, weight=1)
        self.left_panel.grid_rowconfigure(2, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)

        content = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        content.grid(row=1, column=0, padx=48, pady=24, sticky="ew")

        # Brand truck emblem matching the Sidebar logo
        logo = tk.Canvas(
            content,
            width=86,
            height=86,
            bg=AUTH_COLORS["navy"],
            highlightthickness=0,
            bd=0,
        )
        logo.pack(anchor="w", pady=(0, 18))

        logo.create_oval(
            4, 4, 82, 82,
            fill="#1673D5",
            outline="#48A0F5",
            width=2,
        )
        # Truck body
        logo.create_rectangle(
            18, 33, 50, 52,
            fill="#FFFFFF",
            outline="#FFFFFF",
        )
        # Truck cab
        logo.create_polygon(
            50, 37, 62, 37, 70, 47, 70, 52, 50, 52,
            fill="#FFFFFF",
            outline="#FFFFFF",
        )
        # Cab window
        logo.create_rectangle(
            55, 40, 63, 46,
            fill="#1673D5",
            outline="#1673D5",
        )
        # Wheels
        logo.create_oval(
            23, 48, 35, 60,
            fill=AUTH_COLORS["navy"],
            outline="#FFFFFF",
            width=2,
        )
        logo.create_oval(
            54, 48, 66, 60,
            fill=AUTH_COLORS["navy"],
            outline="#FFFFFF",
            width=2,
        )

        ctk.CTkLabel(
            content,
            text="LogiTrack Pro",
            font=("Segoe UI", 36, "bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w")

        ctk.CTkLabel(
            content,
            text="Smart Logistics. Better Tomorrow.",
            font=("Segoe UI", 15),
            text_color="#C5D5EA",
        ).pack(anchor="w", pady=(6, 26))

        divider = ctk.CTkFrame(
            content,
            height=2,
            width=72,
            fg_color=AUTH_COLORS["accent"],
            corner_radius=2,
        )
        divider.pack(anchor="w", pady=(0, 26))

        features = [
            ("◎", "Live Shipment Tracking", "Monitor every route and delivery milestone in real time."),
            ("▣", "Fleet & Driver Control", "Coordinate vehicles, drivers, and warehouse capacity."),
            ("▥", "Analytics & Reports", "Turn logistics operations data into clear insights."),
        ]

        for icon, title, desc in features:
            row = ctk.CTkFrame(
                content,
                fg_color=AUTH_COLORS["navy_soft"],
                corner_radius=10,
                border_width=1,
                border_color=AUTH_COLORS["navy_line"],
            )
            row.pack(fill="x", pady=6)

            badge = ctk.CTkFrame(
                row,
                width=36,
                height=36,
                fg_color="#1673D5",
                corner_radius=8,
            )
            badge.pack(side="left", padx=(14, 12), pady=12)
            badge.pack_propagate(False)
            ctk.CTkLabel(
                badge,
                text=icon,
                font=("Segoe UI Symbol", 16, "bold"),
                text_color="#FFFFFF",
            ).pack(expand=True)

            text_col = ctk.CTkFrame(row, fg_color="transparent")
            text_col.pack(side="left", fill="x", expand=True, padx=(0, 14), pady=10)
            ctk.CTkLabel(
                text_col,
                text=title,
                font=("Segoe UI", 13, "bold"),
                text_color="#FFFFFF",
                anchor="w",
            ).pack(anchor="w")
            ctk.CTkLabel(
                text_col,
                text=desc,
                font=("Segoe UI", 11),
                text_color="#A9BCD4",
                anchor="w",
                wraplength=310,
                justify="left",
            ).pack(anchor="w", pady=(2, 0))

        ctk.CTkLabel(
            self.left_panel,
            text="LogiTrack Pro  •  Logistics Management & Analytics Suite",
            font=("Segoe UI", 11),
            text_color="#7E97B8",
        ).grid(row=2, column=0, sticky="sw", padx=48, pady=22)


def make_label(parent, text: str, pady=(12, 4)) -> ctk.CTkLabel:
    lbl = ctk.CTkLabel(
        parent,
        text=text,
        font=("Segoe UI", 12, "bold"),
        text_color=AUTH_COLORS["text"],
        anchor="w",
    )
    lbl.pack(anchor="w", pady=pady)
    return lbl


def make_entry(
    parent,
    placeholder: str,
    width: int = 350,
    show: str | None = None,
) -> ctk.CTkEntry:
    kwargs = {
        "placeholder_text": placeholder,
        "width": width,
        "height": 42,
        "corner_radius": 9,
        "border_width": 1,
        "border_color": AUTH_COLORS["border"],
        "fg_color": AUTH_COLORS["input_bg"],
        "text_color": AUTH_COLORS["text"],
        "font": ("Segoe UI", 13),
    }
    if show:
        kwargs["show"] = show
    entry = ctk.CTkEntry(parent, **kwargs)
    return entry


def make_password_field(parent, placeholder: str, width: int = 350) -> tuple[ctk.CTkFrame, ctk.CTkEntry]:
    """Create a password entry paired with a Show/Hide toggle button."""
    wrapper = ctk.CTkFrame(parent, fg_color="transparent")
    wrapper.pack(fill="x")

    entry = make_entry(wrapper, placeholder, width=width - 66, show="•")
    entry.pack(side="left", fill="x", expand=True)

    state = {"visible": False}

    def toggle():
        state["visible"] = not state["visible"]
        entry.configure(show="" if state["visible"] else "•")
        btn.configure(text="Hide" if state["visible"] else "Show")

    btn = ctk.CTkButton(
        wrapper,
        text="Show",
        width=58,
        height=42,
        corner_radius=9,
        fg_color="#EDF2F8",
        hover_color="#DFE7F2",
        text_color=AUTH_COLORS["text"],
        font=("Segoe UI", 11, "bold"),
        command=toggle,
    )
    btn.pack(side="left", padx=(8, 0))
    return wrapper, entry


def make_status_banner(parent) -> ctk.CTkLabel:
    """Create a hidden-by-default inline banner for error or success messages."""
    banner = ctk.CTkLabel(
        parent,
        text="",
        font=("Segoe UI", 12),
        corner_radius=8,
        wraplength=330,
        justify="left",
        anchor="w",
        padx=12,
        pady=9,
    )
    return banner


def show_banner(banner: ctk.CTkLabel, message: str, kind: str = "error", before=None):
    if kind == "success":
        banner.configure(
            text=message,
            fg_color=AUTH_COLORS["green_bg"],
            text_color=AUTH_COLORS["green"],
        )
    else:
        banner.configure(
            text=message,
            fg_color=AUTH_COLORS["red_bg"],
            text_color=AUTH_COLORS["red"],
        )
    if before is not None:
        banner.pack(fill="x", pady=(10, 6), before=before)
    else:
        banner.pack(fill="x", pady=(10, 6))


def hide_banner(banner: ctk.CTkLabel):
    banner.pack_forget()
