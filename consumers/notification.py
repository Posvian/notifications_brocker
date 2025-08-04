import aio_pika
import json
import logging
from typing import Any, Optional
from models.user import User
from models.notification import Notification, NotificationStatus
from services.delivery import DeliveryGateway


class NotificationConsumer:
    def __init__(self, delivery_gateway: DeliveryGateway):
        self.delivery = delivery_gateway
        self.logger = logging.getLogger(__name__)

    async def process_message(self, message: aio_pika.IncomingMessage):
        async with message.process():
            try:
                data = await self._parse_message(message)
                user = await self._get_user(data["user_id"])
                notification = await self._get_notification(data["notification_id"])

                channel = data["channels"][data["attempt"]]
                target = self._get_target_for_channel(user, channel)

                if not target:
                    error = f"No target for channel {channel}"
                    await self._handle_failure(notification, channel, error, message)
                    return

                status, error = await self.delivery.deliver(
                    channel=channel, target=target, message=data["message"]
                )

                notification.add_attempt(channel, status, error)

                if status == NotificationStatus.DELIVERED:
                    await self._update_notification(notification)
                    return

                if data["attempt"] + 1 < len(data["channels"]):
                    await self._retry_with_next_channel(data, message)
                else:
                    await self._handle_failure(notification, channel, error, message)

            except Exception as e:
                self.logger.error(f"Error processing message: {e}", exc_info=True)
                await message.nack(requeue=False)

    async def _parse_message(self, message: aio_pika.IncomingMessage) -> dict[str, Any]:
        return json.loads(message.body.decode())

    async def _get_user(self, user_id: str) -> User:
        # Здесь должна быть реализация получения пользователя из БД
        return User(id=user_id, name="Test User", email="user@example.com")

    async def _get_notification(self, notification_id: str) -> Notification:
        # Здесь должна быть реализация получения/создания уведомления в БД
        return Notification(id=notification_id, user_id="test", message="Test")

    def _get_target_for_channel(self, user: User, channel: str) -> Optional[str]:
        if channel == "email":
            return user.email
        elif channel == "sms":
            return user.phone
        elif channel == "telegram":
            return user.telegram_id
        return None

    async def _update_notification(self, notification: Notification):
        # Реализация сохранения уведомления в БД
        pass

    async def _retry_with_next_channel(
        self, data: dict[str, Any], message: aio_pika.IncomingMessage
    ):

        data["attempt"] += 1
        default_exchange = await message.channel.exchange_declare()
        await message.channel.default_exchange.publish(
            aio_pika.Message(
                body=json.dumps(data).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            ),
            routing_key="notifications_immediate",
        )

    async def _handle_failure(
        self,
        notification: Notification,
        channel: str,
        error: str,
        message: aio_pika.IncomingMessage,
    ):
        self.logger.error(
            f"Failed to deliver notification {notification.id} via {channel}: {error}"
        )
        await message.channel.default_exchange.publish(
            aio_pika.Message(
                body=message.body, delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            ),
            routing_key="notifications_failed",
        )
        await self._update_notification(notification)
