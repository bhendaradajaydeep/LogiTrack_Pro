from pages.base_page import BasePage
class Page(BasePage):
    def __init__(self,master): super().__init__(master,'Shipment Management','shipments',['shipment_id', 'tracking_number', 'customer_id', 'origin_warehouse', 'destination_warehouse', 'driver_id', 'vehicle_id', 'shipment_date', 'expected_delivery', 'actual_delivery', 'shipment_weight', 'shipping_cost', 'shipment_status', 'priority'])
