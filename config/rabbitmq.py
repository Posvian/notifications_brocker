from .settings import settings

RABBITMQ_CONFIG = {
    "host": settings.rabbitmq_settings.host,
    "port": settings.rabbitmq_settings.port,
    "username": settings.rabbitmq_settings.user,
    "password": settings.rabbitmq_settings.password,
    "exchanges": {
        "notifications": {"type": "direct", "durable": True},
        "notifications_delayed": {
            "type": "x-delayed-message",
            "arguments": {"x-delayed-type": "direct"},
        },
    },
    "queues": {
        "notifications_immediate": {
            "durable": True,
            "arguments": {
                "x-dead-letter-exchange": "notifications_delayed",
                "x-dead-letter-routing-key": "notifications_retry",
            },
        },
        "notifications_retry": {
            "durable": True,
            "arguments": {
                "x-message-ttl": settings.rabbitmq_settings.retry_delay * 1000,
                "x-dead-letter-exchange": "notifications",
                "x-dead-letter-routing-key": "notifications_immediate",
            },
        },
        "notifications_failed": {"durable": True},
    },
    "bindings": {
        "notifications.notifications_immediate": "notifications_immediate",
        "notifications_delayed.notifications_retry": "notifications_retry",
    },
}
