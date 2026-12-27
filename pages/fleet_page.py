from pages.base_page import BasePage
class Page(BasePage):
    def __init__(self,master): super().__init__(master,'Fleet Management','vehicles',['vehicle_id', 'vehicle_number', 'vehicle_type', 'capacity_kg', 'fuel_type', 'fuel_efficiency', 'vehicle_status', 'purchase_date'])
