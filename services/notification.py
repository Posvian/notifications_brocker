from models.user import User
from models.notification import Notification, NotificationStatus
from services.rabbitmq import RabbitMQService


class NotificationService:
    def __init__(self, rabbitmq: RabbitMQService):
        self.rabbitmq = rabbitmq

    async def send_notification(self, user: User, message: str) -> str:
        notification = Notification(
            id=self._generate_id(), user_id=user.id, message=message
        )
        await self.rabbitmq.publish_notification(
            notification_id=notification.id,
            user_id=user.id,
            message=message,
            channels=user.get_channels_sequence(),
        )
        return notification.id

    def _generate_id(self) -> str:
        import uuid

        return str(uuid.uuid4())
