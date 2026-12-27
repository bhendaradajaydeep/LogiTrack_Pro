import customtkinter as ctk
from tkinter import messagebox
from database.connection import test_connection
from config import COLORS
class Page(ctk.CTkFrame):
    def __init__(self,master):
        super().__init__(master,fg_color=COLORS["bg"])
        panel=ctk.CTkFrame(self,fg_color="white"); panel.pack(anchor="nw",padx=22,pady=10)
        ctk.CTkLabel(panel,text="Credentials are loaded securely from .env.",font=("Segoe UI",14)).pack(padx=25,pady=20)
        ctk.CTkButton(panel,text="Test MySQL Connection",command=self.test).pack(padx=25,pady=(0,25))
    def test(self):
        try: messagebox.showinfo("Connected",f"Connected to database: {test_connection()}")
        except Exception as e: messagebox.showerror("Connection failed",str(e))
