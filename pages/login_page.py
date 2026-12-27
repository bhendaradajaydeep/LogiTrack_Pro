import customtkinter as ctk
from tkinter import messagebox
from config import APP_USERNAME,APP_PASSWORD,COLORS
class LoginPage(ctk.CTkFrame):
    def __init__(self,master,on_success):
        super().__init__(master,fg_color="white"); self.on_success=on_success
        left=ctk.CTkFrame(self,fg_color=COLORS["navy"],corner_radius=0); left.pack(side="left",fill="both",expand=True)
        ctk.CTkLabel(left,text="🚚",font=("Segoe UI",78)).pack(pady=(110,10))
        ctk.CTkLabel(left,text="LogiTrack Pro",font=("Segoe UI",34,"bold"),text_color="white").pack()
        ctk.CTkLabel(left,text="Smart Logistics. Better Tomorrow.",text_color="#C5D5EA").pack(pady=10)
        right=ctk.CTkFrame(self,fg_color="white"); right.pack(side="left",fill="both",expand=True)
        ctk.CTkLabel(right,text="Login to Continue",font=("Segoe UI",24,"bold")).pack(pady=(120,25))
        self.user=ctk.CTkEntry(right,placeholder_text="Username",width=300); self.user.pack(pady=8)
        self.password=ctk.CTkEntry(right,placeholder_text="Password",show="*",width=300); self.password.pack(pady=8)
        ctk.CTkButton(right,text="Login",width=300,command=self.login).pack(pady=18)
        ctk.CTkLabel(right,text="Credentials configured in .env",text_color=COLORS["muted"]).pack()
    def login(self):
        if self.user.get()==APP_USERNAME and self.password.get()==APP_PASSWORD: self.on_success()
        else: messagebox.showerror("Login failed","Incorrect username or password.")
