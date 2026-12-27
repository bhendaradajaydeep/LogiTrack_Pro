import customtkinter as ctk
from config import COLORS
class MetricCard(ctk.CTkFrame):
    def __init__(self,master,label,value,accent):
        super().__init__(master,fg_color="white",border_color=COLORS["border"],border_width=1,corner_radius=12)
        ctk.CTkLabel(self,text=label,text_color=COLORS["muted"],font=("Segoe UI",12,"bold")).pack(anchor="w",padx=16,pady=(13,3))
        ctk.CTkLabel(self,text=str(value),text_color=accent,font=("Segoe UI",24,"bold")).pack(anchor="w",padx=16,pady=(0,13))
