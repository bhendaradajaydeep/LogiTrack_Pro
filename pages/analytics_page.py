import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from config import COLORS
from database.connection import fetch_all, fetch_one

BLUE = "#1A64E8"
BLUE_LIGHT = "#60A5FA"
GREEN = "#18A957"
ORANGE = "#F08A00"
RED = "#E03131"
PURPLE = "#5546C7"
INK = "#141F33"
MUTED = "#6B7A90"
GRID = "#EAF0F7"
BORDER = "#E3EAF4"
WHITE = "#FFFFFF"
BG = COLORS.get("bg", "#F3F6FB")

TABS = ["Sales Analysis", "Delivery Performance", "Route Analysis", "Delay Analysis"]


class Page(ctk.CTkFrame):
    """Modern Analytics & Insights page with tabbed bar chart, donut, and 3 KPI cards."""

    def __init__(self, master):
        super().__init__(master, fg_color=BG, corner_radius=0)
        self.active_tab = TABS[0]
        self.bar_labels = []
        self.bar_values = []
        self.bar_title = "Revenue Trend"
        self.status_rows = []

        self._build_tabs()
        self._build_charts_row()
        self._build_kpi_row()
        self._load_all()

    def _build_tabs(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=(10, 8))

        self.tab_buttons = {}
        for tab in TABS:
            btn = ctk.CTkButton(
                bar,
                text=tab,
                height=34,
                corner_radius=8,
                fg_color=BLUE if tab == self.active_tab else WHITE,
                hover_color="#1456B8" if tab == self.active_tab else "#EDF3FC",
                text_color=WHITE if tab == self.active_tab else INK,
                border_width=0 if tab == self.active_tab else 1,
                border_color=BORDER,
                font=("Segoe UI", 11, "bold"),
                command=lambda t=tab: self._switch_tab(t),
            )
            btn.pack(side="left", padx=(0, 8))
            self.tab_buttons[tab] = btn

        ctk.CTkButton(
            bar,
            text="↻ Refresh",
            width=90,
            height=34,
            corner_radius=8,
            fg_color="#EDF3FC",
            hover_color="#DCE7F9",
            text_color=BLUE,
            font=("Segoe UI", 11, "bold"),
            command=self._load_all,
        ).pack(side="right")

    def _switch_tab(self, tab_name):
        self.active_tab = tab_name
        for name, btn in self.tab_buttons.items():
            active = name == tab_name
            btn.configure(
                fg_color=BLUE if active else WHITE,
                hover_color="#1456B8" if active else "#EDF3FC",
                text_color=WHITE if active else INK,
                border_width=0 if active else 1,
            )
        self._load_tab_data()

    def _build_charts_row(self):
        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.pack(fill="both", expand=True, padx=14, pady=4)
        mid.grid_columnconfigure(0, weight=60, uniform="ana")
        mid.grid_columnconfigure(1, weight=40, uniform="ana")
        mid.grid_rowconfigure(0, weight=1)

        # Left Bar Chart Card
        b_card = ctk.CTkFrame(mid, fg_color=WHITE, corner_radius=14, border_width=1, border_color=BORDER)
        b_card.grid(row=0, column=0, sticky="nsew", padx=6, pady=4)
        self.bar_title_lbl = ctk.CTkLabel(b_card, text="Revenue Trend", font=("Segoe UI", 15, "bold"), text_color=INK)
        self.bar_title_lbl.pack(anchor="w", padx=18, pady=(14, 2))
        self.bar_canvas = tk.Canvas(b_card, bg=WHITE, highlightthickness=0, bd=0, height=250)
        self.bar_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.bar_canvas.bind("<Configure>", self._draw_bars)

        # Right Donut Card
        d_card = ctk.CTkFrame(mid, fg_color=WHITE, corner_radius=14, border_width=1, border_color=BORDER)
        d_card.grid(row=0, column=1, sticky="nsew", padx=6, pady=4)
        ctk.CTkLabel(d_card, text="Delivery Performance", font=("Segoe UI", 15, "bold"), text_color=INK).pack(anchor="w", padx=18, pady=(14, 2))
        self.donut_canvas = tk.Canvas(d_card, bg=WHITE, highlightthickness=0, bd=0, height=250)
        self.donut_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.donut_canvas.bind("<Configure>", self._draw_donut)

    def _build_kpi_row(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=(8, 16))
        for i in range(3):
            row.grid_columnconfigure(i, weight=1, uniform="akpi")

        self.kpi_labels = {}
        specs = [
            ("total", "Total Shipments", "▣", "#EBF3FF", BLUE),
            ("ontime", "On-Time Delivery", "✓", "#E7F8EE", GREEN),
            ("revenue", "Total Paid Revenue", "₹", "#F5F3FF", PURPLE),
        ]
        for i, (key, title, icon, icon_bg, icon_fg) in enumerate(specs):
            card = ctk.CTkFrame(row, fg_color=WHITE, corner_radius=14, border_width=1, border_color=BORDER, height=96)
            card.grid(row=0, column=i, sticky="ew", padx=6)
            card.pack_propagate(False)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=18, pady=14)

            badge = ctk.CTkFrame(inner, width=44, height=44, corner_radius=22, fg_color=icon_bg)
            badge.pack(side="left", padx=(0, 14))
            badge.pack_propagate(False)
            ctk.CTkLabel(badge, text=icon, text_color=icon_fg, font=("Segoe UI", 18, "bold")).pack(expand=True)

            col = ctk.CTkFrame(inner, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(col, text=title, text_color=MUTED, font=("Segoe UI", 11, "bold"), anchor="w").pack(anchor="w")
            val_lbl = ctk.CTkLabel(col, text="—", text_color=INK, font=("Segoe UI", 22, "bold"), anchor="w")
            val_lbl.pack(anchor="w")
            self.kpi_labels[key] = val_lbl

    def _load_all(self):
        try:
            self.status_rows = fetch_all("SELECT shipment_status, COUNT(*) AS total FROM shipments GROUP BY shipment_status")
            total = sum(int(r.get("total") or 0) for r in self.status_rows)
            delivered = sum(int(r.get("total") or 0) for r in self.status_rows if str(r.get("shipment_status", "")).lower() == "delivered")
            pct = round(delivered * 100 / total) if total else 0
            paid = fetch_one("SELECT COALESCE(SUM(payment_amount), 0) AS rev FROM payments WHERE payment_status = 'Paid'") or {}
            rev = float(paid.get("rev") or 0)
            rev_str = f"₹{rev / 1_000_000:.2f}M" if rev >= 1_000_000 else (f"₹{rev / 100_000:.2f}L" if rev >= 100_000 else f"₹{rev:,.0f}")

            self.kpi_labels["total"].configure(text=f"{total:,}")
            self.kpi_labels["ontime"].configure(text=f"{pct}%")
            self.kpi_labels["revenue"].configure(text=rev_str)

            self._draw_donut()
            self._load_tab_data()
        except Exception as exc:
            messagebox.showerror("Analytics error", str(exc))

    def _load_tab_data(self):
        try:
            if self.active_tab == "Sales Analysis":
                rows = fetch_all("""
                    SELECT DATE_FORMAT(payment_date, '%b') AS label,
                           COALESCE(SUM(CASE WHEN payment_status='Paid' THEN payment_amount ELSE 0 END), 0) AS val
                    FROM payments WHERE payment_date IS NOT NULL
                    GROUP BY DATE_FORMAT(payment_date, '%Y-%m'), DATE_FORMAT(payment_date, '%b')
                    ORDER BY MIN(payment_date)
                """)
                self.bar_title = "Revenue Trend (Paid ₹)"
            elif self.active_tab == "Delivery Performance":
                rows = fetch_all("""
                    SELECT DATE_FORMAT(shipment_date, '%b') AS label,
                           COUNT(*) AS val
                    FROM shipments WHERE shipment_date IS NOT NULL
                    GROUP BY DATE_FORMAT(shipment_date, '%Y-%m'), DATE_FORMAT(shipment_date, '%b')
                    ORDER BY MIN(shipment_date)
                """)
                self.bar_title = "Shipments by Month"
            elif self.active_tab == "Route Analysis":
                rows = fetch_all("""
                    SELECT w.city AS label, COUNT(*) AS val
                    FROM shipments s
                    INNER JOIN warehouses w ON s.origin_warehouse = w.warehouse_id
                    GROUP BY w.city ORDER BY val DESC LIMIT 6
                """)
                self.bar_title = "Top Origin Routes"
            else:
                rows = fetch_all("""
                    SELECT shipment_status AS label, COUNT(*) AS val
                    FROM shipments GROUP BY shipment_status ORDER BY val DESC
                """)
                self.bar_title = "Shipment Status & Delays"

            self.bar_title_lbl.configure(text=self.bar_title)
            self.bar_labels = [str(r.get("label") or "") for r in rows]
            self.bar_values = [float(r.get("val") or 0) for r in rows]
            self._draw_bars()
        except Exception as exc:
            messagebox.showerror("Analytics error", str(exc))

    def _draw_bars(self, _event=None):
        c = self.bar_canvas
        w, h = max(c.winfo_width(), 280), max(c.winfo_height(), 180)
        c.delete("all")
        if not self.bar_values:
            c.create_text(w / 2, h / 2, text="No analytics data available", fill=MUTED, font=("Segoe UI", 11))
            return

        left, right, top, bottom = 56, w - 20, 22, h - 34
        ch = bottom - top
        maximum = max(self.bar_values + [1])

        for i in range(5):
            y = bottom - ch * i / 4
            val = maximum * i / 4
            c.create_line(left, y, right, y, fill=GRID)
            lbl = f"{val/1000:.0f}k" if val >= 1000 else f"{val:.0f}"
            c.create_text(left - 10, y, text=lbl, anchor="e", fill=MUTED, font=("Segoe UI", 9))

        slot = (right - left) / max(len(self.bar_values), 1)
        bw = min(40, slot * 0.56)
        for i, (lbl, val) in enumerate(zip(self.bar_labels, self.bar_values)):
            cx = left + slot * (i + 0.5)
            bh = ch * val / maximum if maximum else 0
            color = RED if ("delay" in lbl.lower()) else (BLUE if i % 2 == 0 else BLUE_LIGHT)
            c.create_rectangle(cx - bw / 2, bottom - bh, cx + bw / 2, bottom, fill=color, outline="")
            c.create_text(cx, bottom + 16, text=lbl[:10], fill=MUTED, font=("Segoe UI", 9))

    def _draw_donut(self, _event=None):
        c = self.donut_canvas
        w, h = max(c.winfo_width(), 240), max(c.winfo_height(), 180)
        c.delete("all")
        total = sum(int(r.get("total") or 0) for r in self.status_rows)
        if total == 0:
            c.create_text(w / 2, h / 2, text="No status data", fill=MUTED, font=("Segoe UI", 11))
            return

        vals = {"Delivered": 0, "Pending": 0, "Delayed": 0}
        for r in self.status_rows:
            st = str(r.get("shipment_status") or "").lower()
            amt = int(r.get("total") or 0)
            if st == "delivered":
                vals["Delivered"] += amt
            elif st == "delayed":
                vals["Delayed"] += amt
            else:
                vals["Pending"] += amt

        pal = {"Delivered": GREEN, "Pending": ORANGE, "Delayed": RED}
        rad = max(48, min(78, (h - 32) / 2, (w - 140) / 2))
        cx = max(rad + 22, w * 0.36)
        cy = h / 2
        start = 90
        for lbl, amt in vals.items():
            if amt <= 0:
                continue
            ext = -360 * amt / total
            c.create_arc(cx - rad, cy - rad, cx + rad, cy + rad, start=start, extent=ext, style=tk.PIESLICE, fill=pal[lbl], outline=WHITE, width=2)
            start += ext

        inner = rad * 0.62
        c.create_oval(cx - inner, cy - inner, cx + inner, cy + inner, fill=WHITE, outline=WHITE)
        pct = round(vals["Delivered"] * 100 / total)
        c.create_text(cx, cy, text=f"{pct}%", fill=INK, font=("Segoe UI", 22, "bold"))

        lx = cx + rad + 24
        ly = cy - 28
        for lbl, amt in vals.items():
            c.create_oval(lx, ly - 5, lx + 10, ly + 5, fill=pal[lbl], outline=pal[lbl])
            c.create_text(lx + 18, ly, text=f"{lbl} ({amt})", anchor="w", fill=INK, font=("Segoe UI", 10, "bold"))
            ly += 28
