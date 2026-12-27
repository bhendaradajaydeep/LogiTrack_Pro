import customtkinter as ctk

from config import APP_NAME
from pages.login_page import LoginPage   


from pages.app_shell import AppShell


class LogiTrackApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_NAME)
        self.geometry("1440x900")
        self.minsize(1100, 700)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.show_login()

    def show_login(self):
        for widget in self.winfo_children():
            widget.destroy()

        login_page = LoginPage(self, self.show_app)
        login_page.pack(fill="both", expand=True)

    def show_app(self):
        for widget in self.winfo_children():
            widget.destroy()

        AppShell(self, on_logout=self.show_login)


if __name__ == "__main__":
    app = LogiTrackApp()
    app.mainloop()
