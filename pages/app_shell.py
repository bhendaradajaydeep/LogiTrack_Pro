import customtkinter as ctk

from config import COLORS
from components.sidebar import Sidebar
from components.header import Header

from pages.dashboard_page import Page as Dashboard
from pages.shipments_page import Page as Shipments
from pages.tracking_page import Page as Tracking
from pages.customers_page import Page as Customers
from pages.fleet_page import Page as Fleet
from pages.drivers_page import Page as Drivers
from pages.warehouses_page import Page as Warehouses
from pages.delivery_page import Page as Delivery
from pages.analytics_page import Page as Analytics
from pages.reports_page import Page as Reports
from pages.settings_page import Page as Settings
from pages.profile_page import Page as Profile


class AppShell(ctk.CTkFrame):
    PAGES = {
        "dashboard": ("Dashboard", Dashboard),
        "shipments": ("Shipment Management", Shipments),
        "tracking": ("Tracking Management", Tracking),
        "customers": ("Customer Management", Customers),
        "fleet": ("Fleet Management", Fleet),
        "drivers": ("Driver Management", Drivers),
        "warehouses": ("Warehouse Management", Warehouses),
        "delivery": ("Delivery Operations", Delivery),
        "analytics": ("Data Analytics", Analytics),
        "reports": ("Reports & Export", Reports),
        "settings": ("Settings", Settings),
        "profile": ("My Profile", Profile),
    }

    def __init__(self, master, on_logout=None, current_user=None):
        super().__init__(master, fg_color=COLORS["bg"])
        self.pack(fill="both", expand=True)
        self.current_user = current_user or {}
        self.user_display_name = self.current_user.get("full_name") or self.current_user.get("username") or "Jay Patel"

        self.sidebar = Sidebar(
            self,
            navigate=self.navigate,
            on_logout=on_logout
        )
        self.sidebar.pack(side="left", fill="y")

        self.main = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg"],
            corner_radius=0
        )
        self.main.pack(side="left", fill="both", expand=True)

        self.header = Header(
            self.main,
            "Dashboard",
            user_name=self.user_display_name,
            on_profile_click=self.open_profile,
        )
        self.header.pack(fill="x", padx=18)

        self.page_host = ctk.CTkFrame(
            self.main,
            fg_color=COLORS["bg"],
            corner_radius=0
        )
        self.page_host.pack(fill="both", expand=True)

        self.navigate("dashboard")

    def open_profile(self):
        self.navigate("profile")

    def _on_profile_updated(self, updated_user):
        self.current_user = updated_user
        self.user_display_name = (
            updated_user.get("full_name")
            or updated_user.get("username")
            or self.user_display_name
        )
        if self.header and self.header.winfo_exists():
            self.header.set_user_name(self.user_display_name)

    def navigate(self, key):
        if key not in self.PAGES:
            return

        title, page_class = self.PAGES[key]

        if key in self.sidebar.nav_buttons:
            self.sidebar.set_active(key)

        # Recreate the page frame so each page is refreshed when opened.
        for widget in self.page_host.winfo_children():
            widget.destroy()

        self.header.destroy()
        self.header = Header(
            self.main,
            title,
            user_name=self.user_display_name,
            on_profile_click=self.open_profile,
        )
        self.header.pack(fill="x", padx=18, before=self.page_host)

        if key == "profile":
            page = page_class(
                self.page_host,
                current_user=self.current_user,
                on_profile_updated=self._on_profile_updated,
            )
        else:
            page = page_class(self.page_host)
        page.pack(fill="both", expand=True)
