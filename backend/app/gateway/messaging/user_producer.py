from app.gateway.messaging.producer import BaseProducer

class UserProducer(BaseProducer):
    def __init__(self):
        super().__init__(topic="users")

    def send_user_event(self, user_id: str, action: str, data: dict):
        event = {
            "id": user_id,
            "action": action,
            "data": data
        }
        self.send(key=user_id, event_data=event)
