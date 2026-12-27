import tkinter as tk
from datetime import date

import customtkinter as ctk
from tkinter import messagebox

from database.connection import fetch_one, fetch_all
from config import COLORS


# ---------------------------------------------------------------------
# LogiTrack Pro dashboard theme
# ---------------------------------------------------------------------
BLUE = "#2675D8"
BLUE_DARK = "#1456B8"
GREEN = "#19A66A"
ORANGE = "#E99A22"
RED = "#DB4B50"
PURPLE = "#5546C7"
INK = "#17243A"
MUTED = "#718096"
GRID = "#E8EDF5"
WHITE = "#FFFFFF"


class Page(ctk.CTkFrame):
    """
    Dashboard with a Month slicer.

    The selected month filters:
      - Shipment KPI cards, status donut and top origin cities by shipments.shipment_date
      - Revenue KPI and revenue chart by payments.payment_date
      - Delivery trend by shipment date

    "All Months" shows monthly trends. Selecting one month shows a daily
    trend for that month. The SQL uses the actual schema in database.sql.
    Charts are drawn on Tkinter Canvas; Matplotlib is not required here.
    """

    def __init__(self, master):
        super().__init__(master, fg_color=COLORS.get("bg", "#F3F6FB"))

        self.selected_month = None
        self.month_options = {"All Months": None}

        self._delivery_rows = []
        self._shipment_status = []
        self._top_cities = []
        self._revenue_rows = []

        # Four equal KPI columns and two rows of chart cards.
        for column in range(4):
            self.grid_columnconfigure(column, weight=1, uniform="dashboard")
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._build_filter_bar()
        self._build_kpi_cards()
        self._build_charts()

        self.refresh_dashboard()

    # -----------------------------------------------------------------
    # Month slicer / filter bar
    # -----------------------------------------------------------------
    def _build_filter_bar(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(
            row=0, column=0, columnspan=4,
            sticky="ew", padx=18, pady=(10, 3)
        )
        bar.grid_columnconfigure(0, weight=1)

        filter_area = ctk.CTkFrame(
            bar, fg_color=WHITE, corner_radius=10,
            border_width=1, border_color="#E1E8F2"
        )
        filter_area.grid(row=0, column=0, sticky="e")

        ctk.CTkLabel(
            filter_area,
            text="MONTH FILTER",
            text_color=MUTED,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=(12, 5), pady=8)

        self.month_menu = ctk.CTkOptionMenu(
            filter_area,
            values=["All Months"],
            width=135,
            height=32,
            fg_color=BLUE_DARK,
            button_color=BLUE,
            button_hover_color="#104B9C",
            dropdown_fg_color=WHITE,
            dropdown_text_color=INK,
            text_color=WHITE,
            font=("Segoe UI", 11, "bold"),
            command=self._on_month_changed
        )
        self.month_menu.pack(side="left", padx=(0, 8), pady=7)

        ctk.CTkButton(
            filter_area,
            text="Refresh",
            width=72,
            height=32,
            corner_radius=8,
            command=self.refresh_dashboard
        ).pack(side="left", padx=(0, 9), pady=7)

    def _load_month_options(self):
        """
        Get distinct year-month values from both shipment and payment dates.
        The filter displays entries such as 'Jul 2026', avoiding ambiguity
        when the database contains more than one year.
        """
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
                # Ignore malformed month keys rather than crashing the page.
                continue

        previous_value = self.month_menu.get()
        self.month_options = options
        self.month_menu.configure(values=list(options.keys()))

        if previous_value in options:
            self.month_menu.set(previous_value)
        else:
            self.month_menu.set("All Months")

        self.selected_month = self.month_options.get(self.month_menu.get())

    def _on_month_changed(self, selected_label):
        self.selected_month = self.month_options.get(selected_label)
        self.load_data()

    def _selected_date_range(self):
        """Return [first day, first day of next month) for chosen YYYY-MM."""
        if not self.selected_month:
            return None

        year, month = (int(part) for part in self.selected_month.split("-"))
        start = date(year, month, 1)

        if month == 12:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, month + 1, 1)

        return start, end

    def _date_filter(self, column_name, existing_where=False):
        """
        Build a safe date-range condition.

        column_name is only passed as a hard-coded internal SQL column name.
        Date values are passed separately as SQL parameters.
        """
        date_range = self._selected_date_range()
        if date_range is None:
            return "", ()

        connector = " AND " if existing_where else " WHERE "
        return (
            f"{connector}{column_name} >= %s AND {column_name} < %s",
            date_range
        )

    def refresh_dashboard(self):
        try:
            self._load_month_options()
            self.load_data()
        except Exception as exc:
            messagebox.showerror(
                "Dashboard filter error",
                "Month filter load nahi ho paaya.\n\n"
                f"Details: {exc}"
            )

    # -----------------------------------------------------------------
    # KPI cards
    # -----------------------------------------------------------------
    def _build_kpi_cards(self):
        self.kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_frame.grid(
            row=1, column=0, columnspan=4,
            sticky="ew", padx=15, pady=(7, 8)
        )

        for column in range(4):
            self.kpi_frame.grid_columnconfigure(
                column, weight=1, uniform="kpi"
            )

        self.kpi_cards = {}

        definitions = [
            ("total", "Total Shipments", "▣", BLUE),
            ("delivered", "Delivered", "✓", GREEN),
            ("pending", "Pending", "◷", ORANGE),
            ("revenue", "Revenue", "₹", PURPLE),
        ]

        for col, (key, title, symbol, accent) in enumerate(definitions):
            card = ctk.CTkFrame(
                self.kpi_frame,
                fg_color=WHITE,
                corner_radius=13,
                border_width=1,
                border_color="#E1E8F2",
                height=108
            )
            card.grid(row=0, column=col, sticky="nsew", padx=6)
            card.grid_propagate(False)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=13, pady=(10, 0))

            ctk.CTkLabel(
                top,
                text=title,
                text_color=INK,
                font=("Segoe UI", 12, "bold")
            ).pack(side="left")

            ctk.CTkLabel(
                top,
                text=symbol,
                width=27,
                height=27,
                fg_color=accent,
                text_color=WHITE,
                corner_radius=14,
                font=("Segoe UI", 14, "bold")
            ).pack(side="right")

            value = ctk.CTkLabel(
                card,
                text="—",
                text_color=INK,
                font=("Segoe UI", 24, "bold")
            )
            value.pack(anchor="w", padx=13, pady=(4, 0))

            note = ctk.CTkLabel(
                card,
                text="Loading...",
                text_color=accent,
                font=("Segoe UI", 9, "bold")
            )
            note.pack(anchor="w", padx=14, pady=(0, 6))

            self.kpi_cards[key] = (value, note)

    # -----------------------------------------------------------------
    # Chart cards
    # -----------------------------------------------------------------
    def _build_charts(self):
        self.delivery_card, self.delivery_canvas = self._chart_card(
            "Delivery Trend", row=2, col=0, span=2
        )
        self.status_card, self.status_canvas = self._chart_card(
            "Shipment Status", row=2, col=2, span=2
        )
        self.cities_card, self.cities_canvas = self._chart_card(
            "Top Cities", row=3, col=0, span=2
        )
        self.revenue_card, self.revenue_canvas = self._chart_card(
            "Revenue Overview", row=3, col=2, span=2
        )

        self.delivery_canvas.bind("<Configure>", self._redraw_delivery)
        self.status_canvas.bind("<Configure>", self._redraw_status)
        self.cities_canvas.bind("<Configure>", self._redraw_cities)
        self.revenue_canvas.bind("<Configure>", self._redraw_revenue)

    def _chart_card(self, title, row, col, span):
        card = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=13,
            border_width=1,
            border_color="#E1E8F2"
        )
        card.grid(
            row=row,
            column=col,
            columnspan=span,
            sticky="nsew",
            padx=6,
            pady=6
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color=INK,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", padx=14, pady=(9, 1))

        canvas = tk.Canvas(
            card,
            height=190,
            bg=WHITE,
            highlightthickness=0,
            bd=0
        )
        canvas.pack(fill="both", expand=True, padx=8, pady=(0, 7))
        return card, canvas

    # -----------------------------------------------------------------
    # Database loading
    # -----------------------------------------------------------------
    def load_data(self):
        try:
            # Shipment KPIs follow shipments.shipment_date.
            shipment_filter, shipment_params = self._date_filter(
                "shipment_date"
            )

            metrics = fetch_one(f"""
                SELECT
                    COUNT(*) AS total_shipments,
                    COALESCE(SUM(
                        CASE WHEN shipment_status = 'Delivered'
                        THEN 1 ELSE 0 END
                    ), 0) AS delivered_count,
                    COALESCE(SUM(
                        CASE WHEN shipment_status IN ('Pending', 'In Transit')
                        THEN 1 ELSE 0 END
                    ), 0) AS pending_count,
                    COALESCE(SUM(
                        CASE WHEN shipment_status = 'Delayed'
                        THEN 1 ELSE 0 END
                    ), 0) AS delayed_count
                FROM shipments
                {shipment_filter}
            """, shipment_params) or {}

            # Revenue KPI follows payments.payment_date.
            payment_filter, payment_params = self._date_filter(
                "payment_date", existing_where=True
            )

            paid = fetch_one(f"""
                SELECT COALESCE(SUM(payment_amount), 0) AS paid_revenue
                FROM payments
                WHERE payment_status = 'Paid'
                {payment_filter}
            """, payment_params) or {}

            # All Months = monthly points.
            # A selected month = daily points for that month.
            # Every selected non-aggregate expression is also in GROUP BY.
            # ORDER BY MIN(date) keeps chronological order and remains
            # compatible with MySQL sql_mode=ONLY_FULL_GROUP_BY.
            if self.selected_month:
                delivery_query = """
                    SELECT
                        DATE_FORMAT(shipment_date, '%d') AS period_label,
                        SUM(CASE WHEN shipment_status = 'Delivered'
                            THEN 1 ELSE 0 END) AS delivered_count,
                        SUM(CASE WHEN shipment_status IN ('Pending', 'In Transit')
                            THEN 1 ELSE 0 END) AS pending_count
                    FROM shipments
                    WHERE shipment_date >= %s AND shipment_date < %s
                    GROUP BY DATE_FORMAT(shipment_date, '%d')
                    ORDER BY MIN(shipment_date)
                """
                delivery_params = self._selected_date_range()
            else:
                delivery_query = """
                    SELECT
                        DATE_FORMAT(shipment_date, '%b %Y') AS period_label,
                        SUM(CASE WHEN shipment_status = 'Delivered'
                            THEN 1 ELSE 0 END) AS delivered_count,
                        SUM(CASE WHEN shipment_status IN ('Pending', 'In Transit')
                            THEN 1 ELSE 0 END) AS pending_count
                    FROM shipments
                    WHERE shipment_date IS NOT NULL
                    GROUP BY DATE_FORMAT(shipment_date, '%b %Y')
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
                INNER JOIN warehouses w
                    ON s.origin_warehouse = w.warehouse_id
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
                        COALESCE(SUM(
                            CASE WHEN payment_status = 'Paid'
                            THEN payment_amount ELSE 0 END
                        ), 0) AS revenue
                    FROM payments
                    WHERE payment_date >= %s AND payment_date < %s
                    GROUP BY DATE_FORMAT(payment_date, '%d')
                    ORDER BY MIN(payment_date)
                """
                revenue_params = self._selected_date_range()
            else:
                revenue_query = """
                    SELECT
                        DATE_FORMAT(payment_date, '%b %Y') AS period_label,
                        COALESCE(SUM(
                            CASE WHEN payment_status = 'Paid'
                            THEN payment_amount ELSE 0 END
                        ), 0) AS revenue
                    FROM payments
                    WHERE payment_date IS NOT NULL
                    GROUP BY DATE_FORMAT(payment_date, '%b %Y')
                    ORDER BY MIN(payment_date)
                """
                revenue_params = ()

            revenue_rows = fetch_all(revenue_query, revenue_params)

            selected_label = self.month_menu.get()
            self._set_kpi(
                "total",
                f"{int(metrics.get('total_shipments') or 0):,}",
                selected_label
            )
            self._set_kpi(
                "delivered",
                f"{int(metrics.get('delivered_count') or 0):,}",
                "Delivered shipments"
            )
            self._set_kpi(
                "pending",
                f"{int(metrics.get('pending_count') or 0):,}",
                f"{int(metrics.get('delayed_count') or 0):,} delayed"
            )
            self._set_kpi(
                "revenue",
                self._format_currency(paid.get("paid_revenue") or 0),
                "Paid payments"
            )

            self._delivery_rows = delivery_rows
            self._shipment_status = status_rows
            self._top_cities = city_rows
            self._revenue_rows = revenue_rows
            self._redraw_all()

        except Exception as exc:
            messagebox.showerror(
                "Dashboard database error",
                "Dashboard data load nahi ho paaya.\n\n"
                f"Details: {exc}\n\n"
                "MySQL server, .env credentials aur logistics_db schema check karein."
            )
            for key in self.kpi_cards:
                self._set_kpi(key, "—", "Database error")

    def _date_filter_for_alias(self, column_name):
        """Date range clause for queries that already have a WHERE clause."""
        if not self.selected_month:
            return ""
        return f" AND {column_name} >= %s AND {column_name} < %s"

    def _set_kpi(self, key, value, note):
        value_label, note_label = self.kpi_cards[key]
        value_label.configure(text=value)
        note_label.configure(text=note)

    # -----------------------------------------------------------------
    # Formatting and chart redraws
    # -----------------------------------------------------------------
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

    def _redraw_delivery(self, _event=None):
        canvas = self.delivery_canvas
        width = max(canvas.winfo_width(), 250)
        height = max(canvas.winfo_height(), 150)
        canvas.delete("all")

        rows = self._delivery_rows
        if not rows:
            self._empty_chart(canvas, width, height, "No shipment trend data")
            return

        left, right = 40, width - 18
        top, bottom = 23, height - 30
        chart_height = bottom - top

        maximum = max(
            [int(row.get("delivered_count") or 0) for row in rows] +
            [int(row.get("pending_count") or 0) for row in rows] + [1]
        )
        maximum = max(4, ((maximum + 3) // 4) * 4)

        for tick in range(5):
            y = bottom - chart_height * tick / 4
            value = int(maximum * tick / 4)
            canvas.create_line(left, y, right, y, fill=GRID)
            canvas.create_text(
                left - 8, y, text=str(value), anchor="e",
                fill=MUTED, font=("Segoe UI", 8)
            )

        count = len(rows)
        x_positions = [
            left + (right - left) * (index / max(count - 1, 1))
            for index in range(count)
        ]

        for x, row in zip(x_positions, rows):
            canvas.create_text(
                x, bottom + 14,
                text=str(row.get("period_label") or ""),
                fill=MUTED, font=("Segoe UI", 8)
            )

        def draw_series(field, color):
            points = []
            for x, row in zip(x_positions, rows):
                value = int(row.get(field) or 0)
                y = bottom - (value / maximum) * chart_height
                points.extend([x, y])

            if len(points) >= 4:
                canvas.create_line(
                    *points, fill=color, width=2.5, smooth=True
                )

            for x, row in zip(x_positions, rows):
                value = int(row.get(field) or 0)
                y = bottom - (value / maximum) * chart_height
                canvas.create_oval(
                    x - 3, y - 3, x + 3, y + 3,
                    fill=color, outline=color
                )

        draw_series("delivered_count", BLUE)
        draw_series("pending_count", ORANGE)

        # Legend
        canvas.create_oval(width-178, 7, width-170, 15,
                           fill=BLUE, outline=BLUE)
        canvas.create_text(width-164, 11, text="Delivered", anchor="w",
                           fill=MUTED, font=("Segoe UI", 8))
        canvas.create_oval(width-92, 7, width-84, 15,
                           fill=ORANGE, outline=ORANGE)
        canvas.create_text(width-78, 11, text="Pending", anchor="w",
                           fill=MUTED, font=("Segoe UI", 8))

    def _redraw_status(self, _event=None):
        canvas = self.status_canvas
        width = max(canvas.winfo_width(), 250)
        height = max(canvas.winfo_height(), 150)
        canvas.delete("all")

        total = sum(int(row.get("total") or 0) for row in self._shipment_status)
        if total == 0:
            self._empty_chart(canvas, width, height, "No shipment status data")
            return

        values = {
            "Delivered": 0,
            "Pending": 0,
            "Delayed": 0,
            "Cancelled": 0
        }

        for row in self._shipment_status:
            status = str(row.get("shipment_status") or "").strip().lower()
            amount = int(row.get("total") or 0)

            if status == "delivered":
                values["Delivered"] += amount
            elif status in ("pending", "in transit"):
                values["Pending"] += amount
            elif status == "delayed":
                values["Delayed"] += amount
            elif status == "cancelled":
                values["Cancelled"] += amount
            else:
                values["Pending"] += amount

        palette = {
            "Delivered": GREEN,
            "Pending": ORANGE,
            "Delayed": RED,
            "Cancelled": "#A7B0BE"
        }

        radius = max(45, min(72, (height - 20) / 2, (width - 145) / 2))
        center_x = max(radius + 20, width * 0.34)
        center_y = height * 0.49
        start_angle = 90

        for label, amount in values.items():
            if amount <= 0:
                continue
            extent = -360 * amount / total
            canvas.create_arc(
                center_x-radius, center_y-radius,
                center_x+radius, center_y+radius,
                start=start_angle, extent=extent,
                style=tk.PIESLICE,
                fill=palette[label], outline=WHITE, width=2
            )
            start_angle += extent

        inner = radius * 0.62
        canvas.create_oval(
            center_x-inner, center_y-inner,
            center_x+inner, center_y+inner,
            fill=WHITE, outline=WHITE
        )

        delivered_percent = values["Delivered"] * 100 / total
        canvas.create_text(
            center_x, center_y - 7,
            text=f"{delivered_percent:.0f}%",
            fill=INK, font=("Segoe UI", 19, "bold")
        )
        canvas.create_text(
            center_x, center_y + 15,
            text="Delivered", fill=MUTED,
            font=("Segoe UI", 9, "bold")
        )

        legend_x = min(width - 110, center_x + radius + 20)
        legend_y = center_y - 35

        for label, amount in values.items():
            if amount == 0:
                continue
            canvas.create_oval(
                legend_x, legend_y, legend_x+9, legend_y+9,
                fill=palette[label], outline=palette[label]
            )
            canvas.create_text(
                legend_x+15, legend_y+4,
                text=label, anchor="w",
                fill=INK, font=("Segoe UI", 8)
            )
            canvas.create_text(
                width-9, legend_y+4,
                text=str(amount), anchor="e",
                fill=MUTED, font=("Segoe UI", 8)
            )
            legend_y += 23

    def _redraw_cities(self, _event=None):
        canvas = self.cities_canvas
        width = max(canvas.winfo_width(), 250)
        height = max(canvas.winfo_height(), 150)
        canvas.delete("all")

        rows = self._top_cities
        if not rows:
            self._empty_chart(canvas, width, height, "No city data")
            return

        maximum = max(int(row.get("total") or 0) for row in rows) or 1
        label_width = min(105, max(75, int(width * 0.25)))
        bar_left = label_width + 8
        bar_right = width - 52
        bar_width = max(30, bar_right - bar_left)

        row_gap = (height - 20) / max(len(rows), 1)
        bar_height = min(15, row_gap * 0.48)

        for index, row in enumerate(rows):
            y = 10 + index * row_gap + row_gap / 2
            city = str(row.get("city_name") or "")[:15]
            value = int(row.get("total") or 0)

            canvas.create_text(
                5, y, text=city, anchor="w",
                fill=INK, font=("Segoe UI", 9)
            )
            canvas.create_rectangle(
                bar_left, y-bar_height/2,
                bar_right, y+bar_height/2,
                fill="#EDF2F8", outline=""
            )

            actual_right = bar_left + bar_width * value / maximum
            canvas.create_rectangle(
                bar_left, y-bar_height/2,
                actual_right, y+bar_height/2,
                fill=BLUE, outline=""
            )
            canvas.create_text(
                width-8, y, text=f"{value:,}", anchor="e",
                fill=INK, font=("Segoe UI", 9, "bold")
            )

    def _redraw_revenue(self, _event=None):
        canvas = self.revenue_canvas
        width = max(canvas.winfo_width(), 250)
        height = max(canvas.winfo_height(), 150)
        canvas.delete("all")

        rows = self._revenue_rows
        if not rows:
            self._empty_chart(canvas, width, height, "No payment data")
            return

        values = [float(row.get("revenue") or 0) for row in rows]
        maximum = max(values + [1])
        total_revenue = sum(values)

        left, right = 38, width - 15
        top, bottom = 34, height - 30
        chart_height = bottom - top

        canvas.create_text(
            left, 13, text=self._format_currency(total_revenue),
            anchor="w", fill=INK, font=("Segoe UI", 18, "bold")
        )

        period_caption = (
            f"Daily revenue - {self.month_menu.get()}"
            if self.selected_month else "Paid revenue by month"
        )
        canvas.create_text(
            right, 15, text=period_caption,
            anchor="e", fill=MUTED, font=("Segoe UI", 8)
        )

        slot = (right - left) / max(len(rows), 1)
        bar_width = min(30, slot * 0.60)

        for index, row in enumerate(rows):
            value = float(row.get("revenue") or 0)
            center_x = left + slot * (index + 0.5)
            bar_height = chart_height * value / maximum if maximum else 0

            canvas.create_rectangle(
                center_x-bar_width/2, bottom-bar_height,
                center_x+bar_width/2, bottom,
                fill=BLUE, outline=""
            )
            canvas.create_text(
                center_x, bottom+13,
                text=str(row.get("period_label") or ""),
                fill=MUTED, font=("Segoe UI", 8)
            )

    @staticmethod
    def _empty_chart(canvas, width, height, message):
        canvas.create_text(
            width / 2, height / 2,
            text=message, fill=MUTED,
            font=("Segoe UI", 10)
        )
