from app.gateway.messaging.producer import BaseProducer

class ContactProducer(BaseProducer):
    def __init__(self):
        super().__init__(topic="contacts")

    def send_contact_event(self, contact_id: str, action: str, data: dict):
        event = {
            "id": contact_id,
            "action": action,
            "data": data
        }
        self.send(key=contact_id, event_data=event)
