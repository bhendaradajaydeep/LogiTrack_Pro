from pages.base_page import BasePage
class Page(BasePage):
    def __init__(self,master): super().__init__(master,'Delivery Operations','shipments',['shipment_id', 'tracking_number', 'shipment_status', 'expected_delivery', 'actual_delivery', 'driver_id', 'vehicle_id'])
