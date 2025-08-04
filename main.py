import asyncio
import logging
from services.rabbitmq import RabbitMQService
from services.delivery import DeliveryGateway
from consumers.notification import NotificationConsumer


async def main():
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    rabbitmq = RabbitMQService()
    delivery_gateway = DeliveryGateway()
    consumer = NotificationConsumer(delivery_gateway)

    try:
        logger.info("Connecting to RabbitMQ...")
        await rabbitmq.connect()

        logger.info("Starting consumers...")
        channel = await rabbitmq.connection.channel()
        queue = await channel.get_queue("notifications_immediate")
        await queue.consume(consumer.process_message)

        logger.info("Service started. Waiting for messages...")
        while True:
            await asyncio.sleep(1)

    except asyncio.CancelledError:
        logger.info("Shutting down...")
    finally:
        await rabbitmq.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
