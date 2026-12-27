import tkinter as tk
from datetime import date

import customtkinter as ctk
from tkinter import messagebox

from config import COLORS
from database.connection import fetch_all, fetch_one


# ---------------------------------------------------------------------
# LogiTrack Pro dashboard theme (matched to reference screenshot)
# ---------------------------------------------------------------------
BLUE = "#1A64E8"
BLUE_LIGHT = "#4C9AFF"
BLUE_DARK = "#1456B8"
GREEN = "#18A957"
ORANGE = "#F08A00"
RED = "#E03131"
PURPLE = "#3F35C9"
INK = "#141F33"
MUTED = "#6B7A90"
GRID = "#EAF0F7"
WHITE = "#FFFFFF"
BG = COLORS.get("bg", "#F3F6FB")
CARD_BORDER = "#E3EAF4"

KPI_STYLES = [
    ("total", "Total Shipments", "🚚", BLUE, "#F3F8FF", "#C9DFFF", BLUE),
    ("delivered", "Delivered", "✓", GREEN, "#F0FBF5", "#BCE8CE", GREEN),
    ("pending", "Pending", "↓", ORANGE, "#FFF8EE", "#F8D5A3", RED),
    ("revenue", "Revenue", "₹", PURPLE, "#F5F3FF", "#D7CEFF", PURPLE),
]

BAR_GRADIENT = ["#BBD8FF", "#88BCFF", "#559BFF", "#2E7EF7", "#1A64E8", "#1456B8"]


class Page(ctk.CTkFrame):
    """Modern LogiTrack Pro dashboard matching the reference layout and live MySQL data."""

    def __init__(self, master):
        super().__init__(master, fg_color=BG)

        self.selected_month = None
        self.month_options = {"All Months": None}

        self._delivery_rows = []
        self._shipment_status = []
        self._top_cities = []
        self._revenue_rows = []
        self._total_revenue_display = "₹0"
        self._delivered_pct = 0
        self._revenue_growth_text = "Paid revenue"

        # Responsive outer grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=52)
        self.grid_rowconfigure(3, weight=48)

        self._build_filter_bar()
        self._build_kpi_cards()
        self._build_middle_row()
        self._build_bottom_row()

        self.refresh_dashboard()

    # -----------------------------------------------------------------
    # Compact Month slicer / filter bar
    # -----------------------------------------------------------------
    def _build_filter_bar(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(4, 2))
        bar.grid_columnconfigure(0, weight=1)

        filter_area = ctk.CTkFrame(
            bar,
            fg_color=WHITE,
            corner_radius=10,
            border_width=1,
            border_color=CARD_BORDER,
        )
        filter_area.grid(row=0, column=0, sticky="e")

        ctk.CTkLabel(
            filter_area,
            text="PERIOD",
            text_color=MUTED,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(12, 6), pady=6)

        self.month_menu = ctk.CTkOptionMenu(
            filter_area,
            values=["All Months"],
            width=132,
            height=30,
            corner_radius=8,
            fg_color=BLUE,
            button_color=BLUE_DARK,
            button_hover_color="#0F469A",
            dropdown_fg_color=WHITE,
            dropdown_text_color=INK,
            text_color=WHITE,
            font=("Segoe UI", 11, "bold"),
            command=self._on_month_changed,
        )
        self.month_menu.pack(side="left", padx=(0, 8), pady=5)

        ctk.CTkButton(
            filter_area,
            text="Refresh",
            width=70,
            height=30,
            corner_radius=8,
            fg_color="#EDF3FC",
            hover_color="#DCE7F9",
            text_color=BLUE_DARK,
            font=("Segoe UI", 11, "bold"),
            command=self.refresh_dashboard,
        ).pack(side="left", padx=(0, 8), pady=5)

    def _load_month_options(self):
        rows = fetch_all("""
            SELECT month_key
            FROM (
                SELECT DATE_FORMAT(shipment_date, '%Y-%m') AS month_key
                FROM shipments
                WHERE shipment_date IS NOT NULL

                UNION

                SELECT DATE_FORMAT(payment_date, '%Y-%m') AS month_key
                FROM payments
                WHERE payment_date IS NOT NULL
            ) AS available_months
            WHERE month_key IS NOT NULL
            ORDER BY month_key DESC
        """)

        options = {"All Months": None}
        for row in rows:
            month_key = row.get("month_key")
            if not month_key:
                continue
            try:
                year, month = (int(part) for part in str(month_key).split("-"))
                display = date(year, month, 1).strftime("%b %Y")
                options[display] = f"{year:04d}-{month:02d}"
            except (TypeError, ValueError):
                continue

        previous_value = self.month_menu.get()
        self.month_options = options
        self.month_menu.configure(values=list(options.keys()))
        self.month_menu.set(previous_value if previous_value in options else "All Months")
        self.selected_month = self.month_options.get(self.month_menu.get())

    def _on_month_changed(self, selected_label):
        self.selected_month = self.month_options.get(selected_label)
        self.load_data()

    def _selected_date_range(self):
        if not self.selected_month:
            return None
        year, month = (int(part) for part in self.selected_month.split("-"))
        start = date(year, month, 1)
        end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
        return start, end

    def _date_filter(self, column_name, existing_where=False):
        date_range = self._selected_date_range()
        if date_range is None:
            return "", ()
        connector = " AND " if existing_where else " WHERE "
        return f"{connector}{column_name} >= %s AND {column_name} < %s", date_range

    def _date_filter_for_alias(self, column_name):
        if not self.selected_month:
            return ""
        return f" AND {column_name} >= %s AND {column_name} < %s"

    def refresh_dashboard(self):
        try:
            self._load_month_options()
            self.load_data()
        except Exception as exc:
            messagebox.showerror(
                "Dashboard filter error",
                f"Month filter load nahi ho paaya.\n\nDetails: {exc}",
            )

    # -----------------------------------------------------------------
    # Top Row: 4 soft-tinted KPI cards matching reference screenshot
    # -----------------------------------------------------------------
    def _build_kpi_cards(self):
        self.kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_frame.grid(row=1, column=0, sticky="ew", padx=14, pady=(6, 6))

        for column in range(4):
            self.kpi_frame.grid_columnconfigure(column, weight=1, uniform="kpi")

        self.kpi_cards = {}

        for col, (key, title, symbol, badge_color, card_bg, border_color, trend_color) in enumerate(KPI_STYLES):
            card = ctk.CTkFrame(
                self.kpi_frame,
                fg_color=card_bg,
                corner_radius=14,
                border_width=1,
                border_color=border_color,
                height=124,
            )
            card.grid(row=0, column=col, sticky="nsew", padx=6)
            card.grid_propagate(False)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=16, pady=(14, 2))

            badge = ctk.CTkFrame(
                top,
                width=36,
                height=36,
                corner_radius=18,
                fg_color=badge_color,
            )
            badge.pack(side="left", padx=(0, 10))
            badge.pack_propagate(False)

            badge_font = ("Segoe UI Emoji", 16) if key == "total" else ("Segoe UI", 16, "bold")
            ctk.CTkLabel(
                badge,
                text=symbol,
                text_color=WHITE,
                font=badge_font,
            ).pack(expand=True)

            ctk.CTkLabel(
                top,
                text=title,
                text_color=INK,
                font=("Segoe UI", 13, "bold"),
                anchor="w",
            ).pack(side="left")

            value_lbl = ctk.CTkLabel(
                card,
                text="—",
                text_color=INK,
                font=("Segoe UI", 28, "bold"),
                anchor="w",
            )
            value_lbl.pack(anchor="w", padx=18, pady=(2, 0))

            note_lbl = ctk.CTkLabel(
                card,
                text="Loading...",
                text_color=trend_color,
                font=("Segoe UI", 11, "bold"),
                anchor="w",
            )
            note_lbl.pack(anchor="w", padx=18, pady=(0, 10))

            self.kpi_cards[key] = (value_lbl, note_lbl)

    # -----------------------------------------------------------------
    # Middle Row: Delivery Trend (65%) + Shipment Status Donut (35%)
    # -----------------------------------------------------------------
    def _build_middle_row(self):
        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.grid(row=2, column=0, sticky="nsew", padx=14, pady=4)
        mid.grid_columnconfigure(0, weight=65, uniform="mid")
        mid.grid_columnconfigure(1, weight=35, uniform="mid")
        mid.grid_rowconfigure(0, weight=1)

        # Delivery Trend card with inline legend on header
        d_card = ctk.CTkFrame(
            mid,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER,
        )
        d_card.grid(row=0, column=0, sticky="nsew", padx=6, pady=4)

        d_header = ctk.CTkFrame(d_card, fg_color="transparent")
        d_header.pack(fill="x", padx=18, pady=(12, 2))
        ctk.CTkLabel(
            d_header,
            text="Delivery Trend",
            text_color=INK,
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left")

        legend = ctk.CTkFrame(d_header, fg_color="transparent")
        legend.pack(side="right")
        ctk.CTkLabel(legend, text="●", text_color=BLUE, font=("Segoe UI", 11)).pack(side="left", padx=(0, 4))
        ctk.CTkLabel(legend, text="Delivered", text_color=INK, font=("Segoe UI", 11)).pack(side="left", padx=(0, 14))
        ctk.CTkLabel(legend, text="●", text_color=ORANGE, font=("Segoe UI", 11)).pack(side="left", padx=(0, 4))
        ctk.CTkLabel(legend, text="Pending", text_color=INK, font=("Segoe UI", 11)).pack(side="left")

        self.delivery_canvas = tk.Canvas(d_card, bg=WHITE, highlightthickness=0, bd=0, height=220)
        self.delivery_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self.delivery_canvas.bind("<Configure>", self._redraw_delivery)

        # Shipment Status Donut card
        s_card = ctk.CTkFrame(
            mid,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER,
        )
        s_card.grid(row=0, column=1, sticky="nsew", padx=6, pady=4)

        ctk.CTkLabel(
            s_card,
            text="Shipment Status",
            text_color=INK,
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", padx=18, pady=(12, 0))

        self.status_canvas = tk.Canvas(s_card, bg=WHITE, highlightthickness=0, bd=0, height=220)
        self.status_canvas.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.status_canvas.bind("<Configure>", self._redraw_status)

    # -----------------------------------------------------------------
    # Bottom Row: Top Cities (48%) + Revenue Overview (52%)
    # -----------------------------------------------------------------
    def _build_bottom_row(self):
        bot = ctk.CTkFrame(self, fg_color="transparent")
        bot.grid(row=3, column=0, sticky="nsew", padx=14, pady=(4, 12))
        bot.grid_columnconfigure(0, weight=48, uniform="bot")
        bot.grid_columnconfigure(1, weight=52, uniform="bot")
        bot.grid_rowconfigure(0, weight=1)

        # Top Cities
        c_card = ctk.CTkFrame(
            bot,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER,
        )
        c_card.grid(row=0, column=0, sticky="nsew", padx=6, pady=4)

        ctk.CTkLabel(
            c_card,
            text="Top Cities",
            text_color=INK,
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", padx=18, pady=(12, 2))

        self.cities_canvas = tk.Canvas(c_card, bg=WHITE, highlightthickness=0, bd=0, height=190)
        self.cities_canvas.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self.cities_canvas.bind("<Configure>", self._redraw_cities)

        # Revenue Overview
        r_card = ctk.CTkFrame(
            bot,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER,
        )
        r_card.grid(row=0, column=1, sticky="nsew", padx=6, pady=4)

        ctk.CTkLabel(
            r_card,
            text="Revenue Overview",
            text_color=INK,
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", padx=18, pady=(12, 2))

        self.revenue_canvas = tk.Canvas(r_card, bg=WHITE, highlightthickness=0, bd=0, height=190)
        self.revenue_canvas.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self.revenue_canvas.bind("<Configure>", self._redraw_revenue)

    # -----------------------------------------------------------------
    # Database loading (reuses existing MySQL logistics_db queries)
    # -----------------------------------------------------------------
    def load_data(self):
        try:
            shipment_filter, shipment_params = self._date_filter("shipment_date")
            metrics = fetch_one(f"""
                SELECT
                    COUNT(*) AS total_shipments,
                    COALESCE(SUM(CASE WHEN shipment_status = 'Delivered' THEN 1 ELSE 0 END), 0) AS delivered_count,
                    COALESCE(SUM(CASE WHEN shipment_status IN ('Pending', 'In Transit') THEN 1 ELSE 0 END), 0) AS pending_count,
                    COALESCE(SUM(CASE WHEN shipment_status = 'Delayed' THEN 1 ELSE 0 END), 0) AS delayed_count
                FROM shipments
                {shipment_filter}
            """, shipment_params) or {}

            payment_filter, payment_params = self._date_filter("payment_date", existing_where=True)
            paid = fetch_one(f"""
                SELECT COALESCE(SUM(payment_amount), 0) AS paid_revenue
                FROM payments
                WHERE payment_status = 'Paid'
                {payment_filter}
            """, payment_params) or {}

            if self.selected_month:
                delivery_query = """
                    SELECT
                        DATE_FORMAT(shipment_date, '%d') AS period_label,
                        SUM(CASE WHEN shipment_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_count,
                        SUM(CASE WHEN shipment_status IN ('Pending', 'In Transit') THEN 1 ELSE 0 END) AS pending_count
                    FROM shipments
                    WHERE shipment_date >= %s AND shipment_date < %s
                    GROUP BY DATE_FORMAT(shipment_date, '%d')
                    ORDER BY MIN(shipment_date)
                """
                delivery_params = self._selected_date_range()
            else:
                delivery_query = """
                    SELECT
                        DATE_FORMAT(shipment_date, '%b') AS period_label,
                        SUM(CASE WHEN shipment_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_count,
                        SUM(CASE WHEN shipment_status IN ('Pending', 'In Transit') THEN 1 ELSE 0 END) AS pending_count
                    FROM shipments
                    WHERE shipment_date IS NOT NULL
                    GROUP BY DATE_FORMAT(shipment_date, '%Y-%m'), DATE_FORMAT(shipment_date, '%b')
                    ORDER BY MIN(shipment_date)
                """
                delivery_params = ()

            delivery_rows = fetch_all(delivery_query, delivery_params)

            status_rows = fetch_all(f"""
                SELECT shipment_status, COUNT(*) AS total
                FROM shipments
                {shipment_filter}
                GROUP BY shipment_status
                ORDER BY total DESC
            """, shipment_params)

            city_rows = fetch_all(f"""
                SELECT w.city AS city_name, COUNT(*) AS total
                FROM shipments s
                INNER JOIN warehouses w ON s.origin_warehouse = w.warehouse_id
                WHERE w.city IS NOT NULL
                {self._date_filter_for_alias("s.shipment_date")}
                GROUP BY w.city
                ORDER BY total DESC
                LIMIT 5
            """, shipment_params)

            if self.selected_month:
                revenue_query = """
                    SELECT
                        DATE_FORMAT(payment_date, '%d') AS period_label,
                        COALESCE(SUM(CASE WHEN payment_status = 'Paid' THEN payment_amount ELSE 0 END), 0) AS revenue
                    FROM payments
                    WHERE payment_date >= %s AND payment_date < %s
                    GROUP BY DATE_FORMAT(payment_date, '%d')
                    ORDER BY MIN(payment_date)
                """
                revenue_params = self._selected_date_range()
            else:
                revenue_query = """
                    SELECT
                        DATE_FORMAT(payment_date, '%b') AS period_label,
                        COALESCE(SUM(CASE WHEN payment_status = 'Paid' THEN payment_amount ELSE 0 END), 0) AS revenue
                    FROM payments
                    WHERE payment_date IS NOT NULL
                    GROUP BY DATE_FORMAT(payment_date, '%Y-%m'), DATE_FORMAT(payment_date, '%b')
                    ORDER BY MIN(payment_date)
                """
                revenue_params = ()

            revenue_rows = fetch_all(revenue_query, revenue_params)

            total_ship = int(metrics.get("total_shipments") or 0)
            delivered = int(metrics.get("delivered_count") or 0)
            pending = int(metrics.get("pending_count") or 0)
            delayed = int(metrics.get("delayed_count") or 0)
            total_rev = float(paid.get("paid_revenue") or 0)

            delivered_pct = round(delivered * 100 / total_ship) if total_ship else 0
            pending_pct = round(pending * 100 / total_ship) if total_ship else 0
            self._delivered_pct = delivered_pct
            self._total_revenue_display = self._format_currency(total_rev)

            # Calculate revenue trend between last two periods if available
            rev_vals = [float(r.get("revenue") or 0) for r in revenue_rows]
            if len(rev_vals) >= 2 and rev_vals[-2] > 0:
                change = ((rev_vals[-1] - rev_vals[-2]) / rev_vals[-2]) * 100
                arrow = "↑" if change >= 0 else "↓"
                self._revenue_growth_text = f"{arrow} {abs(change):.0f}% vs last period"
            else:
                self._revenue_growth_text = "↑ Paid revenue"

            self._set_kpi("total", f"{total_ship:,}", f"↑ {self.month_menu.get()}")
            self._set_kpi("delivered", f"{delivered:,}", f"↑ {delivered_pct}% delivered")
            self._set_kpi("pending", f"{pending:,}", f"↓ {pending_pct}% • {delayed} delayed")
            self._set_kpi("revenue", self._total_revenue_display, self._revenue_growth_text)

            self._delivery_rows = delivery_rows
            self._shipment_status = status_rows
            self._top_cities = city_rows
            self._revenue_rows = revenue_rows
            self._redraw_all()

        except Exception as exc:
            messagebox.showerror(
                "Dashboard database error",
                f"Dashboard data load nahi ho paaya.\n\nDetails: {exc}",
            )
            for key in self.kpi_cards:
                self._set_kpi(key, "—", "Database error")

    def _set_kpi(self, key, value, note):
        value_lbl, note_lbl = self.kpi_cards[key]
        value_lbl.configure(text=value)
        note_lbl.configure(text=note)

    @staticmethod
    def _format_currency(amount):
        amount = float(amount or 0)
        if amount >= 1_000_000:
            return f"₹{amount / 1_000_000:.2f}M"
        if amount >= 100_000:
            return f"₹{amount / 100_000:.2f}L"
        return f"₹{amount:,.0f}"

    def _redraw_all(self):
        self._redraw_delivery()
        self._redraw_status()
        self._redraw_cities()
        self._redraw_revenue()

    # -----------------------------------------------------------------
    # Chart 1: Delivery Trend (dual line chart)
    # -----------------------------------------------------------------
    def _redraw_delivery(self, _event=None):
        canvas = self.delivery_canvas
        width = max(canvas.winfo_width(), 280)
        height = max(canvas.winfo_height(), 170)
        canvas.delete("all")

        rows = self._delivery_rows
        if not rows:
            self._empty_chart(canvas, width, height, "No shipment trend data")
            return

        left, right = 42, width - 22
        top, bottom = 18, height - 30
        chart_height = bottom - top

        maximum = max(
            [int(r.get("delivered_count") or 0) for r in rows]
            + [int(r.get("pending_count") or 0) for r in rows]
            + [1]
        )
        maximum = max(4, ((maximum + 3) // 4) * 4)

        for tick in range(5):
            y = bottom - chart_height * tick / 4
            value = int(maximum * tick / 4)
            canvas.create_line(left, y, right, y, fill=GRID, width=1)
            canvas.create_text(
                left - 10, y, text=str(value), anchor="e",
                fill=MUTED, font=("Segoe UI", 9),
            )

        count = len(rows)
        x_positions = [
            left + (right - left) * (i / max(count - 1, 1))
            for i in range(count)
        ]

        for x, row in zip(x_positions, rows):
            canvas.create_text(
                x, bottom + 16,
                text=str(row.get("period_label") or ""),
                fill=MUTED, font=("Segoe UI", 9),
            )

        def draw_series(field, color):
            coords = []
            for x, row in zip(x_positions, rows):
                y = bottom - (int(row.get(field) or 0) / maximum) * chart_height
                coords.append((x, y))

            if len(coords) >= 2:
                flat = [v for pt in coords for v in pt]
                canvas.create_line(*flat, fill=color, width=3, capstyle="round", joinstyle="round")

            for x, y in coords:
                canvas.create_oval(
                    x - 4.5, y - 4.5, x + 4.5, y + 4.5,
                    fill=color, outline=WHITE, width=1.8,
                )

        draw_series("delivered_count", BLUE)
        draw_series("pending_count", ORANGE)

    # -----------------------------------------------------------------
    # Chart 2: Shipment Status (centered donut + bottom legend)
    # -----------------------------------------------------------------
    def _redraw_status(self, _event=None):
        canvas = self.status_canvas
        width = max(canvas.winfo_width(), 240)
        height = max(canvas.winfo_height(), 170)
        canvas.delete("all")

        total = sum(int(r.get("total") or 0) for r in self._shipment_status)
        if total == 0:
            self._empty_chart(canvas, width, height, "No shipment status data")
            return

        values = {"Delivered": 0, "Pending": 0, "Delayed": 0}
        for row in self._shipment_status:
            status = str(row.get("shipment_status") or "").strip().lower()
            amount = int(row.get("total") or 0)
            if status == "delivered":
                values["Delivered"] += amount
            elif status == "delayed":
                values["Delayed"] += amount
            else:
                values["Pending"] += amount

        palette = {"Delivered": GREEN, "Pending": ORANGE, "Delayed": RED}

        radius = max(48, min(82, (height - 54) / 2, (width - 40) / 2))
        cx = width / 2
        cy = (height - 30) / 2 + 2
        start_angle = 90

        for label, amount in values.items():
            if amount <= 0:
                continue
            extent = -360 * amount / total
            canvas.create_arc(
                cx - radius, cy - radius, cx + radius, cy + radius,
                start=start_angle, extent=extent,
                style=tk.PIESLICE, fill=palette[label], outline=WHITE, width=2,
            )
            start_angle += extent

        inner = radius * 0.64
        canvas.create_oval(
            cx - inner, cy - inner, cx + inner, cy + inner,
            fill=WHITE, outline=WHITE,
        )

        pct = round(values["Delivered"] * 100 / total)
        canvas.create_text(cx, cy - 8, text=f"{pct}%", fill=INK, font=("Segoe UI", 22, "bold"))
        canvas.create_text(cx, cy + 16, text="Delivered", fill=INK, font=("Segoe UI", 10, "bold"))

        # Bottom horizontal legend
        items = [("Delivered", GREEN), ("Pending", ORANGE), ("Delayed", RED)]
        spacing = min(98, width / 3.2)
        start_x = cx - spacing
        ly = height - 16
        for idx, (label, color) in enumerate(items):
            lx = start_x + idx * spacing
            canvas.create_oval(lx - 28, ly - 4, lx - 19, ly + 5, fill=color, outline=color)
            canvas.create_text(lx - 14, ly, text=label, anchor="w", fill=INK, font=("Segoe UI", 9, "bold"))

    # -----------------------------------------------------------------
    # Chart 3: Top Cities (rounded horizontal bars)
    # -----------------------------------------------------------------
    def _redraw_cities(self, _event=None):
        canvas = self.cities_canvas
        width = max(canvas.winfo_width(), 260)
        height = max(canvas.winfo_height(), 150)
        canvas.delete("all")

        rows = self._top_cities
        if not rows:
            self._empty_chart(canvas, width, height, "No city data")
            return

        maximum = max(int(r.get("total") or 0) for r in rows) or 1
        label_w = min(110, max(82, int(width * 0.27)))
        bar_left = label_w + 10
        bar_right = width - 56
        max_bar_w = max(40, bar_right - bar_left)

        gap = (height - 16) / max(len(rows), 1)
        bar_h = min(16, max(10, gap * 0.48))

        for i, row in enumerate(rows):
            y = 8 + i * gap + gap / 2
            city = str(row.get("city_name") or "")[:15]
            val = int(row.get("total") or 0)

            canvas.create_text(4, y, text=city, anchor="w", fill=INK, font=("Segoe UI", 10, "bold"))

            # Soft background track
            self._rounded_rect(canvas, bar_left, y - bar_h / 2, bar_right, y + bar_h / 2, bar_h / 2, "#EEF3FA")

            # Active blue bar
            actual_w = max(bar_h, max_bar_w * val / maximum)
            self._rounded_rect(canvas, bar_left, y - bar_h / 2, bar_left + actual_w, y + bar_h / 2, bar_h / 2, BLUE)

            canvas.create_text(width - 8, y, text=f"{val:,}", anchor="e", fill=INK, font=("Segoe UI", 10, "bold"))

    # -----------------------------------------------------------------
    # Chart 4: Revenue Overview (big figure left + gradient bars right)
    # -----------------------------------------------------------------
    def _redraw_revenue(self, _event=None):
        canvas = self.revenue_canvas
        width = max(canvas.winfo_width(), 280)
        height = max(canvas.winfo_height(), 150)
        canvas.delete("all")

        rows = self._revenue_rows
        values = [float(r.get("revenue") or 0) for r in rows] if rows else []

        # Left summary figure
        cy = height * 0.44
        canvas.create_text(
            12, cy - 8,
            text=self._total_revenue_display,
            anchor="w",
            fill=INK,
            font=("Segoe UI", 28, "bold"),
        )
        canvas.create_text(
            14, cy + 28,
            text=self._revenue_growth_text,
            anchor="w",
            fill=GREEN,
            font=("Segoe UI", 12, "bold"),
        )

        if not values:
            return

        # Right side mini ascending gradient bar chart
        chart_left = max(185, width * 0.48)
        chart_right = width - 16
        chart_top = 18
        chart_bottom = height - 26
        chart_h = max(40, chart_bottom - chart_top)

        maximum = max(values + [1])
        display_rows = rows[-6:]
        slot = (chart_right - chart_left) / max(len(display_rows), 1)
        bar_w = min(28, max(12, slot * 0.62))

        for i, row in enumerate(display_rows):
            val = float(row.get("revenue") or 0)
            cx = chart_left + slot * (i + 0.5)
            bh = max(8, chart_h * val / maximum) if val > 0 else 4
            color = BAR_GRADIENT[min(i, len(BAR_GRADIENT) - 1)]

            self._rounded_rect(
                canvas,
                cx - bar_w / 2, chart_bottom - bh,
                cx + bar_w / 2, chart_bottom,
                5,
                color,
            )
            canvas.create_text(
                cx, chart_bottom + 12,
                text=str(row.get("period_label") or ""),
                fill=MUTED,
                font=("Segoe UI", 8),
            )

    @staticmethod
    def _rounded_rect(canvas, x1, y1, x2, y2, radius, fill):
        r = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
        if r <= 0:
            canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="")
            return
        points = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        canvas.create_polygon(points, smooth=True, fill=fill, outline="")

    @staticmethod
    def _empty_chart(canvas, width, height, message):
        canvas.create_text(width / 2, height / 2, text=message, fill=MUTED, font=("Segoe UI", 10))
