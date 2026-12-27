import customtkinter as ctk
from tkinter import messagebox
from database.connection import fetch_all
from components.charts import draw_bar_chart
from config import COLORS
class Page(ctk.CTkFrame):
    def __init__(self,master):
        super().__init__(master,fg_color=COLORS["bg"])
        self.body=ctk.CTkScrollableFrame(self,fg_color="white"); self.body.pack(fill="both",expand=True,padx=22,pady=16)
        try:
            rows=fetch_all("SELECT DATE_FORMAT(shipment_date,'%Y-%m') month,COUNT(*) total FROM shipments GROUP BY month ORDER BY month")
            if rows: draw_bar_chart(self.body,[r["month"] for r in rows],[r["total"] for r in rows],"Shipments by month")
            for r in fetch_all("SELECT shipment_status,COUNT(*) total FROM shipments GROUP BY shipment_status"):
                ctk.CTkLabel(self.body,text=f"{r['shipment_status']}: {r['total']}",font=("Segoe UI",14,"bold")).pack(anchor="w",padx=18,pady=5)
        except Exception as e: messagebox.showerror("Analytics error",str(e))
