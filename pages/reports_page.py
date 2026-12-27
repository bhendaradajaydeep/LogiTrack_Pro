import customtkinter as ctk
from tkinter import messagebox
import pandas as pd
from reportlab.lib.pagesizes import A4,landscape
from reportlab.platypus import SimpleDocTemplate,Table,TableStyle,Paragraph,Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from database.connection import fetch_all
from config import BASE_DIR,COLORS
class Page(ctk.CTkFrame):
    def __init__(self,master):
        super().__init__(master,fg_color=COLORS["bg"])
        ctk.CTkLabel(self,text="Export live records from the MySQL database.",text_color=COLORS["muted"]).pack(anchor="w",padx=22)
        bar=ctk.CTkFrame(self,fg_color="white"); bar.pack(anchor="w",padx=22,pady=16)
        self.kind=ctk.CTkOptionMenu(bar,values=["Shipment Report","Customer Report","Fleet Report","Payment Report"]); self.kind.pack(side="left",padx=12,pady=15)
        ctk.CTkButton(bar,text="Export to Excel",command=self.excel).pack(side="left",padx=8)
        ctk.CTkButton(bar,text="Export to PDF",command=self.pdf).pack(side="left",padx=8)
    def data(self):
        sql={"Shipment Report":"SELECT * FROM shipments","Customer Report":"SELECT * FROM customers",
             "Fleet Report":"SELECT * FROM vehicles","Payment Report":"SELECT * FROM payments"}
        return pd.DataFrame(fetch_all(sql[self.kind.get()]))
    def excel(self):
        try:
            p=BASE_DIR/"exports"/(self.kind.get().lower().replace(" ","_")+".xlsx"); self.data().to_excel(p,index=False)
            messagebox.showinfo("Export complete",f"Saved: {p}")
        except Exception as e: messagebox.showerror("Export failed",str(e))
    def pdf(self):
        try:
            df=self.data(); p=BASE_DIR/"exports"/(self.kind.get().lower().replace(" ","_")+".pdf")
            data=[list(df.columns)]+df.fillna("").astype(str).values.tolist(); table=Table(data,repeatRows=1)
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1456B8")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
            ("GRID",(0,0),(-1,-1),.35,colors.grey),("FONTSIZE",(0,0),(-1,-1),7)]))
            SimpleDocTemplate(str(p),pagesize=landscape(A4)).build([Paragraph(self.kind.get(),getSampleStyleSheet()["Title"]),Spacer(1,12),table])
            messagebox.showinfo("Export complete",f"Saved: {p}")
        except Exception as e: messagebox.showerror("Export failed",str(e))
