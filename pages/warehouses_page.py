from pages.base_page import BasePage
class Page(BasePage):
    def __init__(self,master): super().__init__(master,'Warehouse Management','warehouses',['warehouse_id', 'warehouse_name', 'city', 'state', 'capacity_sqft', 'manager_name', 'warehouse_status'])
