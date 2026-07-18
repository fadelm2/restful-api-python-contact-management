from app.gateway.messaging.producer import BaseProducer

class AddressProducer(BaseProducer):
    def __init__(self):
        super().__init__(topic="addresses")

    def send_address_event(self, address_id: str, action: str, data: dict):
        event = {
            "id": address_id,
            "action": action,
            "data": data
        }
        self.send(key=address_id, event_data=event)
