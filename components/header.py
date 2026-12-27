import customtkinter as ctk
from config import COLORS
class Header(ctk.CTkFrame):
    def __init__(self,master,title):
        super().__init__(master,fg_color="transparent")
        ctk.CTkLabel(self,text=title,font=("Segoe UI",23,"bold"),text_color=COLORS["text"]).pack(side="left",padx=4,pady=12)
        ctk.CTkLabel(self,text="●  Jay Patel  ▾",text_color=COLORS["muted"],font=("Segoe UI",12,"bold")).pack(side="right",padx=18)
