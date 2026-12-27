import os
import subprocess
import sys
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config import BASE_DIR, COLORS
from database.connection import fetch_all

BLUE = "#1A64E8"
BLUE_HOVER = "#1456B8"
GREEN = "#18A957"
RED = "#D9383A"
INK = "#141F33"
MUTED = "#6B7A90"
BORDER = "#E3EAF4"
WHITE = "#FFFFFF"
BG = COLORS.get("bg", "#F3F6FB")

REPORT_SQL = {
    "Shipment Report": "SELECT * FROM shipments",
    "Customer Report": "SELECT * FROM customers",
    "Fleet Report": "SELECT * FROM vehicles",
    "Payment Report": "SELECT * FROM payments",
}


class Page(ctk.CTkFrame):
    """Modern Reports & Export page matching the reference screen."""

    def __init__(self, master):
        super().__init__(master, fg_color=BG, corner_radius=0)
        self.selected_report = "Shipment Report"

        card = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER,
        )
        card.pack(fill="both", expand=True, padx=20, pady=(12, 18))

        # Report type tab bar
        tab_bar = ctk.CTkFrame(card, fg_color="transparent")
        tab_bar.pack(fill="x", padx=24, pady=(20, 14))

        self.tab_buttons = {}
        for name in REPORT_SQL:
            btn = ctk.CTkButton(
                tab_bar,
                text=name,
                height=36,
                corner_radius=9,
                fg_color=BLUE if name == self.selected_report else "#F3F6FB",
                hover_color=BLUE_HOVER if name == self.selected_report else "#E5EDF8",
                text_color=WHITE if name == self.selected_report else INK,
                font=("Segoe UI", 12, "bold"),
                command=lambda n=name: self._select_report(n),
            )
            btn.pack(side="left", padx=(0, 10))
            self.tab_buttons[name] = btn

        ctk.CTkFrame(card, height=1, fg_color=BORDER).pack(fill="x", padx=24, pady=(0, 18))

        self.subtitle = ctk.CTkLabel(
            card,
            text="Export live MySQL records for Shipment Report in Excel, PDF, or preview.",
            text_color=MUTED,
            font=("Segoe UI", 13),
        )
        self.subtitle.pack(anchor="w", padx=24, pady=(0, 18))

        # 3 tinted export cards matching reference screenshot
        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill="x", padx=24, pady=(4, 24))
        for i in range(3):
            grid.grid_columnconfigure(i, weight=1, uniform="rep")

        self._action_tile(
            grid, 0,
            icon="📊",
            title="Export to Excel",
            desc="Download structured .xlsx spreadsheet",
            bg="#EEFBF3",
            border="#B8E6CB",
            btn_color=GREEN,
            btn_hover="#148F4A",
            btn_text="Download Excel",
            cmd=self.excel,
        )
        self._action_tile(
            grid, 1,
            icon="📄",
            title="Export to PDF",
            desc="Generate formatted landscape PDF report",
            bg="#FFF1F2",
            border="#F5C2C7",
            btn_color=RED,
            btn_hover="#B92B2D",
            btn_text="Download PDF",
            cmd=self.pdf,
        )
        self._action_tile(
            grid, 2,
            icon="🖨",
            title="Preview Summary",
            desc="Check live record count & sample rows",
            bg="#F0F6FF",
            border="#C5DCFF",
            btn_color=BLUE,
            btn_hover=BLUE_HOVER,
            btn_text="View Summary",
            cmd=self.preview,
        )

        # Status area
        self.status_box = ctk.CTkLabel(
            card,
            text="",
            font=("Segoe UI", 12, "bold"),
            corner_radius=10,
            height=36,
            anchor="w",
            padx=16,
        )

        # Inline live table preview area (shown when clicking View Summary)
        self.preview_frame = ctk.CTkFrame(
            card,
            fg_color="#F8FAFD",
            corner_radius=12,
            border_width=1,
            border_color=BORDER,
        )
        self.preview_header = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        self.preview_header.pack(fill="x", padx=14, pady=(10, 6))
        self.preview_title = ctk.CTkLabel(
            self.preview_header,
            text="",
            font=("Segoe UI", 13, "bold"),
            text_color=INK,
        )
        self.preview_title.pack(side="left")
        ctk.CTkButton(
            self.preview_header,
            text="✕ Close",
            width=72,
            height=26,
            corner_radius=6,
            fg_color="#E6EDF7",
            hover_color="#D5E0F0",
            text_color=INK,
            font=("Segoe UI", 11, "bold"),
            command=lambda: self.preview_frame.pack_forget(),
        ).pack(side="right")

        self.tree_container = ctk.CTkFrame(self.preview_frame, fg_color=WHITE, corner_radius=8)
        self.tree_container.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _action_tile(self, parent, col, icon, title, desc, bg, border, btn_color, btn_hover, btn_text, cmd):
        tile = ctk.CTkFrame(parent, fg_color=bg, corner_radius=14, border_width=1, border_color=border)
        tile.grid(row=0, column=col, sticky="nsew", padx=8)

        ctk.CTkLabel(tile, text=icon, font=("Segoe UI Emoji", 38)).pack(pady=(26, 8))
        ctk.CTkLabel(tile, text=title, font=("Segoe UI", 16, "bold"), text_color=INK).pack()
        ctk.CTkLabel(tile, text=desc, font=("Segoe UI", 11), text_color=MUTED).pack(pady=(4, 18))
        ctk.CTkButton(
            tile,
            text=btn_text,
            height=38,
            width=155,
            corner_radius=9,
            fg_color=btn_color,
            hover_color=btn_hover,
            text_color=WHITE,
            font=("Segoe UI", 12, "bold"),
            command=cmd,
        ).pack(pady=(0, 24))

    def _select_report(self, name):
        self.selected_report = name
        for k, btn in self.tab_buttons.items():
            active = k == name
            btn.configure(
                fg_color=BLUE if active else "#F3F6FB",
                hover_color=BLUE_HOVER if active else "#E5EDF8",
                text_color=WHITE if active else INK,
            )
        self.subtitle.configure(text=f"Export live MySQL records for {name} in Excel, PDF, or preview.")
        self.status_box.pack_forget()
        self.preview_frame.pack_forget()

    def _show_status(self, text, ok=True):
        self.status_box.configure(
            text=text,
            fg_color="#E7F8EE" if ok else "#FDECEC",
            text_color="#15803D" if ok else "#C92A2A",
        )
        if self.preview_frame.winfo_ismapped():
            self.status_box.pack(fill="x", padx=32, pady=(0, 10), before=self.preview_frame)
        else:
            self.status_box.pack(fill="x", padx=32, pady=(0, 12))

    def data(self):
        return pd.DataFrame(fetch_all(REPORT_SQL[self.selected_report]))

    def _export_dir(self):
        d = BASE_DIR / "exports"
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _ask_save_path(self, extension: str, file_type_label: str) -> Path | None:
        default_name = f"{self.selected_report.lower().replace(' ', '_')}.{extension}"
        selected = filedialog.asksaveasfilename(
            parent=self,
            title=f"Save {self.selected_report}",
            initialdir=str(self._export_dir()),
            initialfile=default_name,
            defaultextension=f".{extension}",
            filetypes=[(file_type_label, f"*.{extension}"), ("All files", "*.*")],
        )
        return Path(selected) if selected else None

    @staticmethod
    def _open_file(path: Path):
        if sys.platform.startswith("win"):
            os.startfile(str(path))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])

    def excel(self):
        path = self._ask_save_path("xlsx", "Excel Workbook")
        if not path:
            return
        try:
            df = self.data()
            df.to_excel(path, index=False)
            self._show_status(f"✓ Saved {len(df)} records to: {path}", ok=True)
            self._open_file(path)
        except Exception as exc:
            self._show_status(f"Export failed: {exc}", ok=False)
            messagebox.showerror("Export failed", str(exc))

    def pdf(self):
        path = self._ask_save_path("pdf", "PDF Document")
        if not path:
            return
        try:
            df = self.data()
            table_data = [list(df.columns)] + df.fillna("").astype(str).values.tolist()
            table = Table(table_data, repeatRows=1)
            table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1456B8")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                ])
            )
            SimpleDocTemplate(str(path), pagesize=landscape(A4)).build([
                Paragraph(self.selected_report, getSampleStyleSheet()["Title"]),
                Spacer(1, 12),
                table,
            ])
            self._show_status(f"✓ PDF generated ({len(df)} records): {path}", ok=True)
            self._open_file(path)
        except Exception as exc:
            self._show_status(f"PDF export failed: {exc}", ok=False)
            messagebox.showerror("Export failed", str(exc))

    def preview(self):
        try:
            df = self.data()
            for w in self.tree_container.winfo_children():
                w.destroy()

            cols = [str(c) for c in df.columns]
            self.preview_title.configure(text=f"{self.selected_report} Preview ({len(df)} records)")

            if df.empty:
                self._show_status(f"No records found for {self.selected_report}.", ok=False)
                ctk.CTkLabel(
                    self.tree_container,
                    text="No records available in this table.",
                    text_color=MUTED,
                    font=("Segoe UI", 12),
                ).pack(pady=30)
                self.preview_frame.pack(fill="both", expand=True, padx=24, pady=(0, 18))
                return

            style = ttk.Style()
            style.theme_use("clam")
            style.configure(
                "Report.Treeview",
                background=WHITE,
                foreground=INK,
                rowheight=30,
                fieldbackground=WHITE,
                borderwidth=0,
                font=("Segoe UI", 10),
            )
            style.configure(
                "Report.Treeview.Heading",
                background="#EDF3FA",
                foreground=INK,
                relief="flat",
                font=("Segoe UI", 10, "bold"),
            )
            style.map("Report.Treeview", background=[("selected", "#DCEBFE")], foreground=[("selected", INK)])

            y_scroll = ttk.Scrollbar(self.tree_container, orient="vertical")
            x_scroll = ttk.Scrollbar(self.tree_container, orient="horizontal")

            tree = ttk.Treeview(
                self.tree_container,
                columns=cols,
                show="headings",
                style="Report.Treeview",
                yscrollcommand=y_scroll.set,
                xscrollcommand=x_scroll.set,
                height=10,
            )
            y_scroll.config(command=tree.yview)
            x_scroll.config(command=tree.xview)

            for c in cols:
                tree.heading(c, text=c.replace("_", " ").title())
                tree.column(c, width=130, minwidth=90, anchor="w", stretch=True)

            tree.tag_configure("odd", background="#F8FAFD")
            tree.tag_configure("even", background=WHITE)

            for idx, row_vals in enumerate(df.fillna("").astype(str).values.tolist()):
                tag = "even" if idx % 2 == 0 else "odd"
                tree.insert("", "end", values=row_vals, tags=(tag,))

            tree.grid(row=0, column=0, sticky="nsew")
            y_scroll.grid(row=0, column=1, sticky="ns")
            x_scroll.grid(row=1, column=0, sticky="ew")
            self.tree_container.grid_rowconfigure(0, weight=1)
            self.tree_container.grid_columnconfigure(0, weight=1)

            self.preview_frame.pack(fill="both", expand=True, padx=24, pady=(0, 18))
            self._show_status(f"✓ Showing {len(df)} live records for {self.selected_report}.", ok=True)
        except Exception as exc:
            self._show_status(f"Preview failed: {exc}", ok=False)
            messagebox.showerror("Preview failed", str(exc))
