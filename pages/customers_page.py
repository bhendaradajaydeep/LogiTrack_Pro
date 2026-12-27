from pages.base_page import BasePage
class Page(BasePage):
    def __init__(self,master): super().__init__(master,'Customer Management','customers',['customer_id', 'customer_name', 'email', 'phone', 'city', 'state', 'customer_type', 'registration_date'])
