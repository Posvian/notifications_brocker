import aio_pika
import json
from config.rabbitmq import RABBITMQ_CONFIG


class RabbitMQService:
    def __init__(self):
        self.connection: aio_pika.RobustConnection | None = None
        self.channel: aio_pika.RobustChannel | None = None

    async def connect(self):
        self.connection = await aio_pika.connect_robust(
            host=RABBITMQ_CONFIG["host"],
            port=RABBITMQ_CONFIG["port"],
            login=RABBITMQ_CONFIG["username"],
            password=RABBITMQ_CONFIG["password"],
        )
        self.channel = await self.connection.channel()
        await self._setup_infrastructure()

    async def _setup_infrastructure(self):
        for name, params in RABBITMQ_CONFIG["exchanges"].items():
            await self.channel.declare_exchange(
                name=name,
                type=params["type"],
                durable=params.get("durable", False),
                arguments=params.get("arguments", None),
            )

        for name, params in RABBITMQ_CONFIG["queues"].items():
            await self.channel.declare_queue(
                name=name,
                durable=params.get("durable", False),
                arguments=params.get("arguments", None),
            )

        for routing, queue in RABBITMQ_CONFIG["bindings"].items():
            exchange_name, routing_key = routing.split(".")
            exchange = await self.channel.get_exchange(exchange_name)
            queue_obj = await self.channel.get_queue(queue)
            await queue_obj.bind(exchange, routing_key)

    async def publish_notification(
        self,
        notification_id: str,
        user_id: str,
        message: str,
        attempt: int = 0,
        channels: list[str] | None = None,
        delay: int | None = None,
    ):
        exchange_name = "notifications_delayed" if delay else "notifications"
        routing_key = "notifications_retry" if delay else "notifications_immediate"

        message_data = {
            "notification_id": notification_id,
            "user_id": user_id,
            "message": message,
            "attempt": attempt,
            "channels": channels or ["telegram", "email", "sms"],
        }

        exchange = await self.channel.get_exchange(exchange_name)

        message = aio_pika.Message(
            body=json.dumps(message_data).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            headers={"x-delay": delay * 1000} if delay else None,
        )

        await exchange.publish(message=message, routing_key=routing_key)

    async def close(self):
        if self.connection:
            await self.connection.close()
