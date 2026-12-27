import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from config import COLORS
from database.connection import fetch_all

BLUE = "#1A64E8"
BLUE_HOVER = "#1456B8"
GREEN = "#18A957"
ORANGE = "#F08A00"
RED = "#E03131"
INK = "#141F33"
MUTED = "#6B7A90"
BORDER = "#E3EAF4"
WHITE = "#FFFFFF"
BG = COLORS.get("bg", "#F3F6FB")

STATUS_COLORS = {
    "delivered": ("#E7F8EE", "#15803D", 4),
    "out for delivery": ("#E8F1FF", "#1A64E8", 3),
    "in transit": ("#E8F1FF", "#1A64E8", 2),
    "pending": ("#FFF4E5", "#C26D00", 1),
    "booked": ("#FFF4E5", "#C26D00", 1),
    "delayed": ("#FDECEC", "#C92A2A", 2),
}


class Page(ctk.CTkFrame):
    """Modern Shipment Tracking page with summary card, timeline, and 4-step stepper."""

    def __init__(self, master):
        super().__init__(master, fg_color=BG, corner_radius=0)

        # Search bar
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=(10, 6))

        self.term = ctk.CTkEntry(
            bar,
            placeholder_text="🔍  Enter Shipment / Tracking Number (e.g. SHP001)",
            height=42,
            corner_radius=10,
            border_width=1,
            border_color=BORDER,
            fg_color=WHITE,
            text_color=INK,
            font=("Segoe UI", 13),
        )
        self.term.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.term.bind("<Return>", lambda _e: self.track())

        ctk.CTkButton(
            bar,
            text="Track",
            width=110,
            height=42,
            corner_radius=10,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            font=("Segoe UI", 13, "bold"),
            command=self.track,
        ).pack(side="left")

        # Quick-select recent tracking chips
        self.chips_row = ctk.CTkFrame(self, fg_color="transparent")
        self.chips_row.pack(fill="x", padx=20, pady=(0, 8))
        self._load_recent_chips()

        # Results container
        self.out = ctk.CTkFrame(self, fg_color="transparent")
        self.out.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self._show_placeholder()

    def _load_recent_chips(self):
        try:
            recent = fetch_all("SELECT tracking_number FROM shipments ORDER BY shipment_id DESC LIMIT 6")
            if not recent:
                return
            ctk.CTkLabel(
                self.chips_row,
                text="Recent:",
                text_color=MUTED,
                font=("Segoe UI", 11, "bold"),
            ).pack(side="left", padx=(2, 8))
            for r in recent:
                tn = r["tracking_number"]
                ctk.CTkButton(
                    self.chips_row,
                    text=tn,
                    height=26,
                    corner_radius=13,
                    fg_color="#EDF3FC",
                    hover_color="#DCE7F9",
                    text_color=BLUE_HOVER,
                    font=("Segoe UI", 11, "bold"),
                    command=lambda val=tn: self._quick_track(val),
                ).pack(side="left", padx=3)
        except Exception:
            pass

    def _quick_track(self, tracking_number: str):
        self.term.delete(0, "end")
        self.term.insert(0, tracking_number)
        self.track()

    def _clear_out(self):
        for w in self.out.winfo_children():
            w.destroy()

    def _show_placeholder(self, msg="Enter a tracking number or pick a recent shipment above to view live tracking."):
        self._clear_out()
        card = ctk.CTkFrame(
            self.out,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        card.pack(fill="both", expand=True)
        ctk.CTkLabel(card, text="📍", font=("Segoe UI Emoji", 42)).pack(pady=(70, 10))
        ctk.CTkLabel(card, text=msg, text_color=MUTED, font=("Segoe UI", 13)).pack()

    def track(self):
        query_val = self.term.get().strip()
        if not query_val:
            self._show_placeholder("Please enter a valid tracking number.")
            return

        try:
            sql = """
                SELECT
                    s.tracking_number,
                    s.shipment_status,
                    s.shipment_date,
                    w1.city AS origin_city,
                    w2.city AS dest_city,
                    t.tracking_date,
                    t.current_location,
                    t.shipment_status AS event_status,
                    t.remarks
                FROM shipments s
                LEFT JOIN warehouses w1 ON s.origin_warehouse = w1.warehouse_id
                LEFT JOIN warehouses w2 ON s.destination_warehouse = w2.warehouse_id
                LEFT JOIN tracking t ON t.shipment_id = s.shipment_id
                WHERE LOWER(s.tracking_number) = LOWER(%s)
                ORDER BY t.tracking_date ASC
            """
            rows = fetch_all(sql, (query_val,))
            if not rows:
                self._show_placeholder(f"No shipment found for '{query_val}'.")
                return

            self._render_tracking(rows)
        except Exception as exc:
            messagebox.showerror("Tracking error", str(exc))

    def _render_tracking(self, rows):
        self._clear_out()
        head_row = rows[0]
        latest = rows[-1]
        status_text = str(head_row.get("shipment_status") or "Pending")
        pill_bg, pill_fg, step_num = STATUS_COLORS.get(status_text.lower(), ("#E8F1FF", BLUE, 2))

        self.out.grid_columnconfigure(0, weight=42, uniform="trk")
        self.out.grid_columnconfigure(1, weight=58, uniform="trk")
        self.out.grid_rowconfigure(0, weight=1)

        # Left summary card
        summary = ctk.CTkFrame(
            self.out,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        summary.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 10))

        s_body = ctk.CTkFrame(summary, fg_color="transparent")
        s_body.pack(fill="both", expand=True, padx=22, pady=20)

        top = ctk.CTkFrame(s_body, fg_color="transparent")
        top.pack(fill="x", pady=(0, 14))
        ctk.CTkLabel(top, text="🚚", font=("Segoe UI Emoji", 28)).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(
            top,
            text=head_row["tracking_number"],
            font=("Segoe UI", 22, "bold"),
            text_color=INK,
        ).pack(side="left")

        ctk.CTkLabel(
            s_body,
            text=f"  ●  {status_text}  ",
            fg_color=pill_bg,
            text_color=pill_fg,
            corner_radius=12,
            height=28,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 18))

        details = [
            ("From", head_row.get("origin_city") or "—"),
            ("To", head_row.get("dest_city") or "—"),
            ("Shipment Date", str(head_row.get("shipment_date") or "—")),
            ("Current Location", latest.get("current_location") or head_row.get("origin_city") or "—"),
            ("Last Updated", str(latest.get("tracking_date") or "—")),
        ]
        for label, val in details:
            row_f = ctk.CTkFrame(s_body, fg_color="transparent")
            row_f.pack(fill="x", pady=5)
            ctk.CTkLabel(row_f, text=f"{label}:", width=130, anchor="w", text_color=MUTED, font=("Segoe UI", 12)).pack(side="left")
            ctk.CTkLabel(row_f, text=val, anchor="w", text_color=INK, font=("Segoe UI", 12, "bold")).pack(side="left")

        # Right card: Event history timeline
        timeline_card = ctk.CTkFrame(
            self.out,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        timeline_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 10))

        ctk.CTkLabel(
            timeline_card,
            text="Tracking History & Route Events",
            font=("Segoe UI", 15, "bold"),
            text_color=INK,
        ).pack(anchor="w", padx=20, pady=(16, 8))

        hist = ctk.CTkScrollableFrame(timeline_card, fg_color=WHITE)
        hist.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        events = [r for r in rows if r.get("tracking_date") or r.get("current_location")]
        if not events:
            ctk.CTkLabel(hist, text="No detailed tracking events recorded yet.", text_color=MUTED).pack(pady=24)
        else:
            for r in reversed(events):
                ev = ctk.CTkFrame(hist, fg_color="#F8FAFD", corner_radius=10, border_width=1, border_color=BORDER)
                ev.pack(fill="x", padx=4, pady=5)

                ctk.CTkLabel(ev, text="●", text_color=GREEN if str(r.get("event_status", "")).lower() == "delivered" else BLUE, font=("Segoe UI", 14)).pack(side="left", padx=(14, 10), pady=10)
                col = ctk.CTkFrame(ev, fg_color="transparent")
                col.pack(side="left", fill="x", expand=True, pady=8, padx=(0, 12))
                ctk.CTkLabel(
                    col,
                    text=f"{r.get('event_status') or status_text}  •  {r.get('current_location') or ''}",
                    font=("Segoe UI", 12, "bold"),
                    text_color=INK,
                    anchor="w",
                ).pack(anchor="w")
                ctk.CTkLabel(
                    col,
                    text=f"{r.get('tracking_date') or ''}  {r.get('remarks') or ''}".strip(),
                    font=("Segoe UI", 11),
                    text_color=MUTED,
                    anchor="w",
                ).pack(anchor="w")

        # Bottom 4-step horizontal stepper
        stepper_card = ctk.CTkFrame(
            self.out,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
            height=94,
        )
        stepper_card.grid(row=1, column=0, columnspan=2, sticky="ew")
        stepper_card.pack_propagate(False)

        canvas = tk.Canvas(stepper_card, bg=WHITE, highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True, padx=24, pady=12)
        canvas.bind("<Configure>", lambda _e: self._draw_stepper(canvas, step_num))

    @staticmethod
    def _draw_stepper(canvas, current_step: int):
        width = max(canvas.winfo_width(), 320)
        height = max(canvas.winfo_height(), 60)
        canvas.delete("all")

        labels = ["Booked", "In Transit", "Out for Delivery", "Delivered"]
        margin = max(60, width * 0.1)
        span = width - 2 * margin
        y = height * 0.36

        for i in range(len(labels) - 1):
            x1 = margin + span * (i / (len(labels) - 1))
            x2 = margin + span * ((i + 1) / (len(labels) - 1))
            line_color = GREEN if (i + 1) < current_step else "#DCE4EE"
            canvas.create_line(x1, y, x2, y, fill=line_color, width=4)

        for i, label in enumerate(labels, start=1):
            x = margin + span * ((i - 1) / (len(labels) - 1))
            done = i <= current_step
            fill = GREEN if done else "#DCE4EE"
            canvas.create_oval(x - 14, y - 14, x + 14, y + 14, fill=fill, outline=WHITE, width=2)
            canvas.create_text(x, y, text="✓" if done else str(i), fill=WHITE if done else MUTED, font=("Segoe UI", 11, "bold"))
            canvas.create_text(x, y + 26, text=label, fill=INK if done else MUTED, font=("Segoe UI", 10, "bold" if done else "normal"))
