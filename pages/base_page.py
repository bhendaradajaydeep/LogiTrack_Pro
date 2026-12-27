import math
from tkinter import messagebox

import customtkinter as ctk

from config import COLORS
from database.connection import execute, fetch_all

BLUE = "#1A64E8"
BLUE_HOVER = "#1456B8"
INK = "#141F33"
MUTED = "#6B7A90"
BORDER = "#E3EAF4"
HEADER_BG = "#EDF3FA"
ROW_ALT = "#F8FAFD"
WHITE = "#FFFFFF"
BG = COLORS.get("bg", "#F3F6FB")

STATUS_STYLES = {
    "delivered": ("#E7F8EE", "#15803D"),
    "active": ("#E7F8EE", "#15803D"),
    "available": ("#E7F8EE", "#15803D"),
    "paid": ("#E7F8EE", "#15803D"),
    "completed": ("#E7F8EE", "#15803D"),
    "in transit": ("#E8F1FF", "#1A64E8"),
    "on delivery": ("#E8F1FF", "#1A64E8"),
    "pending": ("#FFF4E5", "#C26D00"),
    "maintenance": ("#FFF4E5", "#C26D00"),
    "delayed": ("#FDECEC", "#C92A2A"),
    "cancelled": ("#FDECEC", "#C92A2A"),
    "inactive": ("#F1F5F9", "#475569"),
}


class BasePage(ctk.CTkFrame):
    """Modern shared CRUD table page matching the LogiTrack Pro reference design."""

    PAGE_SIZE = 10

    def __init__(self, master, title, table, columns):
        super().__init__(master, fg_color=BG, corner_radius=0)
        self.table = table
        self.columns = columns
        self.page_title = title
        self.rows = []
        self.current_page = 1

        # Top toolbar: search + refresh + primary +Add button
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=(10, 10))

        self.search = ctk.CTkEntry(
            bar,
            placeholder_text=f"🔍  Search {title.replace('Management', '').strip().lower() or 'records'}...",
            width=360,
            height=40,
            corner_radius=10,
            border_width=1,
            border_color=BORDER,
            fg_color=WHITE,
            text_color=INK,
            font=("Segoe UI", 12),
        )
        self.search.pack(side="left", padx=(0, 8))
        self.search.bind("<KeyRelease>", lambda _e: self._on_search())

        ctk.CTkButton(
            bar,
            text="↻ Refresh",
            width=92,
            height=40,
            corner_radius=10,
            fg_color="#EDF3FC",
            hover_color="#DCE7F9",
            text_color=BLUE_HOVER,
            font=("Segoe UI", 12, "bold"),
            command=self.load,
        ).pack(side="left", padx=2)

        singular = self.table.rstrip("s").title()
        ctk.CTkButton(
            bar,
            text=f"+ Add {singular}",
            height=40,
            corner_radius=10,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            text_color=WHITE,
            font=("Segoe UI", 12, "bold"),
            command=self.add_record,
        ).pack(side="right")

        # Main white table card
        card = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        card.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        self.table_frame = ctk.CTkScrollableFrame(card, fg_color=WHITE, corner_radius=12)
        self.table_frame.pack(fill="both", expand=True, padx=8, pady=(8, 4))

        # Pagination footer
        self.footer = ctk.CTkFrame(card, fg_color="transparent", height=44)
        self.footer.pack(fill="x", padx=16, pady=(4, 10))

        self.count_label = ctk.CTkLabel(
            self.footer,
            text="Showing 0 records",
            text_color=MUTED,
            font=("Segoe UI", 11),
        )
        self.count_label.pack(side="left")

        self.pager = ctk.CTkFrame(self.footer, fg_color="transparent")
        self.pager.pack(side="right")

        self.load()

    def _on_search(self):
        self.current_page = 1
        self._render_table()

    def load(self):
        try:
            self.rows = fetch_all(f"SELECT {', '.join(self.columns)} FROM {self.table} ORDER BY 1 DESC")
            self._render_table()
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))

    def _filtered_rows(self):
        term = self.search.get().strip().lower()
        if not term:
            return self.rows
        return [
            r for r in self.rows
            if any(term in str(r.get(c, "")).lower() for c in self.columns)
        ]

    def _render_table(self):
        for w in self.table_frame.winfo_children():
            w.destroy()
        for w in self.pager.winfo_children():
            w.destroy()

        filtered = self._filtered_rows()
        total = len(filtered)
        if total == 0:
            self.count_label.configure(text="Showing 0 records")
            ctk.CTkLabel(
                self.table_frame,
                text="No matching records found.",
                text_color=MUTED,
                font=("Segoe UI", 13),
            ).pack(pady=40)
            return

        total_pages = max(1, math.ceil(total / self.PAGE_SIZE))
        self.current_page = max(1, min(self.current_page, total_pages))
        start_idx = (self.current_page - 1) * self.PAGE_SIZE
        page_rows = filtered[start_idx:start_idx + self.PAGE_SIZE]
        end_idx = start_idx + len(page_rows)
        self.count_label.configure(text=f"Showing {start_idx + 1} to {end_idx} of {total}")

        # Configure responsive grid columns
        num_data_cols = len(self.columns)
        col_widths = [115 for _ in self.columns]
        if num_data_cols > 0:
            col_widths[0] = 68

        head = ctk.CTkFrame(self.table_frame, fg_color=HEADER_BG, corner_radius=8)
        head.pack(fill="x", padx=6, pady=(4, 4))

        for i, col in enumerate(self.columns):
            head.grid_columnconfigure(i, weight=1, minsize=col_widths[i])
            label_text = "#" if i == 0 and col.endswith("_id") else col.replace("_", " ").title()
            ctk.CTkLabel(
                head,
                text=label_text,
                anchor="w",
                text_color=INK,
                font=("Segoe UI", 11, "bold"),
            ).grid(row=0, column=i, sticky="w", padx=10, pady=10)

        head.grid_columnconfigure(num_data_cols, weight=0, minsize=96)
        ctk.CTkLabel(
            head,
            text="Action",
            anchor="center",
            text_color=INK,
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=num_data_cols, sticky="ew", padx=8, pady=10)

        for r_idx, row in enumerate(page_rows):
            bg_color = WHITE if r_idx % 2 == 0 else ROW_ALT
            line = ctk.CTkFrame(self.table_frame, fg_color=bg_color, corner_radius=6)
            line.pack(fill="x", padx=6, pady=1)

            for i, col in enumerate(self.columns):
                line.grid_columnconfigure(i, weight=1, minsize=col_widths[i])
                raw_val = row.get(col)
                text_val = "" if raw_val is None else str(raw_val)
                val_lower = text_val.strip().lower()

                if "status" in col and val_lower in STATUS_STYLES:
                    pill_bg, pill_fg = STATUS_STYLES[val_lower]
                    pill = ctk.CTkLabel(
                        line,
                        text=f"●  {text_val}",
                        fg_color=pill_bg,
                        text_color=pill_fg,
                        corner_radius=12,
                        height=24,
                        padx=10,
                        font=("Segoe UI", 10, "bold"),
                    )
                    pill.grid(row=0, column=i, sticky="w", padx=8, pady=8)
                else:
                    ctk.CTkLabel(
                        line,
                        text=text_val[:26],
                        anchor="w",
                        text_color=INK if i in (0, 1) else MUTED,
                        font=("Segoe UI", 11, "bold" if i == 1 else "normal"),
                    ).grid(row=0, column=i, sticky="w", padx=10, pady=10)

            line.grid_columnconfigure(num_data_cols, weight=0, minsize=96)
            actions = ctk.CTkFrame(line, fg_color="transparent")
            actions.grid(row=0, column=num_data_cols, padx=6, pady=6)

            ctk.CTkButton(
                actions,
                text="✎",
                width=32,
                height=28,
                corner_radius=7,
                fg_color="#EBF3FF",
                hover_color="#D4E6FF",
                text_color=BLUE,
                font=("Segoe UI", 13, "bold"),
                command=lambda r=row: self.edit_record(r),
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions,
                text="🗑",
                width=32,
                height=28,
                corner_radius=7,
                fg_color="#FDECEC",
                hover_color="#F9D2D2",
                text_color="#D9383A",
                font=("Segoe UI Emoji", 12),
                command=lambda r=row: self.delete_record(r),
            ).pack(side="left", padx=2)

        # Render pagination controls
        ctk.CTkButton(
            self.pager,
            text="‹",
            width=30,
            height=28,
            corner_radius=6,
            fg_color="#EDF3FC",
            hover_color="#DCE7F9",
            text_color=INK,
            state="disabled" if self.current_page <= 1 else "normal",
            command=lambda: self._go_page(self.current_page - 1),
        ).pack(side="left", padx=2)

        for p in range(1, total_pages + 1):
            if total_pages > 7 and p not in (1, total_pages) and abs(p - self.current_page) > 1:
                continue
            active = p == self.current_page
            ctk.CTkButton(
                self.pager,
                text=str(p),
                width=30,
                height=28,
                corner_radius=6,
                fg_color=BLUE if active else WHITE,
                hover_color=BLUE_HOVER if active else "#EDF3FC",
                text_color=WHITE if active else INK,
                border_width=0 if active else 1,
                border_color=BORDER,
                font=("Segoe UI", 11, "bold" if active else "normal"),
                command=lambda num=p: self._go_page(num),
            ).pack(side="left", padx=2)

        ctk.CTkButton(
            self.pager,
            text="›",
            width=30,
            height=28,
            corner_radius=6,
            fg_color="#EDF3FC",
            hover_color="#DCE7F9",
            text_color=INK,
            state="disabled" if self.current_page >= total_pages else "normal",
            command=lambda: self._go_page(self.current_page + 1),
        ).pack(side="left", padx=2)

    def _go_page(self, page_num):
        self.current_page = page_num
        self._render_table()

    def form(self, title, row=None):
        win = ctk.CTkToplevel(self)
        win.title(title)
        win.geometry("500x640")
        win.configure(fg_color=BG)
        win.grab_set()

        card = ctk.CTkFrame(
            win,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        card.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 20, "bold"),
            text_color=INK,
        ).pack(anchor="w", padx=24, pady=(20, 8))

        scroll = ctk.CTkScrollableFrame(card, fg_color=WHITE)
        scroll.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        entries = {}
        for col in self.columns[1:]:
            ctk.CTkLabel(
                scroll,
                text=col.replace("_", " ").title(),
                font=("Segoe UI", 11, "bold"),
                text_color=INK,
            ).pack(anchor="w", padx=8, pady=(8, 2))
            ent = ctk.CTkEntry(
                scroll,
                height=38,
                corner_radius=8,
                border_width=1,
                border_color=BORDER,
                fg_color="#F8FAFD",
                text_color=INK,
            )
            ent.pack(fill="x", padx=8)
            if row and row.get(col) is not None:
                ent.insert(0, str(row[col]))
            entries[col] = ent

        def save():
            vals = [entries[c].get().strip() or None for c in self.columns[1:]]
            try:
                if row:
                    sets = ", ".join(f"{c}=%s" for c in self.columns[1:])
                    execute(
                        f"UPDATE {self.table} SET {sets} WHERE {self.columns[0]}=%s",
                        vals + [row[self.columns[0]]],
                    )
                else:
                    cols = ", ".join(self.columns[1:])
                    marks = ", ".join(["%s"] * (len(self.columns) - 1))
                    execute(f"INSERT INTO {self.table} ({cols}) VALUES ({marks})", vals)
                win.destroy()
                self.load()
            except Exception as exc:
                messagebox.showerror("Save failed", str(exc), parent=win)

        ctk.CTkButton(
            card,
            text="Save Record",
            height=42,
            corner_radius=9,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            font=("Segoe UI", 13, "bold"),
            command=save,
        ).pack(fill="x", padx=24, pady=(6, 18))

    def add_record(self):
        self.form("Add " + self.table.rstrip("s").title())

    def edit_record(self, row):
        self.form("Edit " + self.table.rstrip("s").title(), row)

    def delete_record(self, row):
        if messagebox.askyesno("Confirm Delete", "Delete selected record? Foreign-key rules may block this."):
            try:
                execute(f"DELETE FROM {self.table} WHERE {self.columns[0]}=%s", (row[self.columns[0]],))
                self.load()
            except Exception as exc:
                messagebox.showerror("Delete failed", str(exc))
