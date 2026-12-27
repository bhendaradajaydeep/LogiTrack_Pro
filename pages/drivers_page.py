from pages.base_page import BasePage
class Page(BasePage):
    def __init__(self,master): super().__init__(master,'Driver Management','drivers',['driver_id', 'driver_name', 'phone', 'license_number', 'experience_years', 'city', 'driver_status'])
