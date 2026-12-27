import customtkinter as ctk
from tkinter import messagebox
from database.connection import fetch_all
from config import COLORS
class Page(ctk.CTkFrame):
    def __init__(self,master):
        super().__init__(master,fg_color=COLORS["bg"])
        bar=ctk.CTkFrame(self,fg_color="transparent"); bar.pack(fill="x",padx=22)
        self.term=ctk.CTkEntry(bar,placeholder_text="Enter tracking number (e.g. SHP0001)",width=360); self.term.pack(side="left",padx=(0,8))
        ctk.CTkButton(bar,text="Track",command=self.track).pack(side="left")
        self.out=ctk.CTkScrollableFrame(self,fg_color="white"); self.out.pack(fill="both",expand=True,padx=22,pady=16)
    def track(self):
        for w in self.out.winfo_children(): w.destroy()
        try:
            sql=("SELECT s.tracking_number,s.shipment_status,t.tracking_date,t.current_location,"
                 "t.shipment_status AS event_status,t.remarks FROM shipments s LEFT JOIN tracking t "
                 "ON t.shipment_id=s.shipment_id WHERE s.tracking_number=%s ORDER BY t.tracking_date")
            rows=fetch_all(sql,(self.term.get().strip(),))
            if not rows:
                ctk.CTkLabel(self.out,text="Tracking number not found.").pack(pady=20); return
            ctk.CTkLabel(self.out,text=f"{rows[0]['tracking_number']} • Current status: {rows[0]['shipment_status']}",
                         font=("Segoe UI",18,"bold")).pack(anchor="w",padx=15,pady=15)
            for r in rows:
                ctk.CTkLabel(self.out,text=f"● {r['tracking_date'] or 'No event'}   {r['current_location'] or ''}   {r['event_status'] or ''}\n  {r['remarks'] or ''}",
                             justify="left",anchor="w").pack(fill="x",padx=20,pady=8)
        except Exception as e: messagebox.showerror("Tracking error",str(e))
