from datetime import datetime
from enum import Enum
from pydantic import BaseModel


class NotificationStatus(str, Enum):
    PENDING = "pending"
    DELIVERED = "delivered"
    FAILED = "failed"


class DeliveryAttempt(BaseModel):
    timestamp: datetime = datetime.now()
    channel: str
    status: NotificationStatus
    error: str | None = None


class Notification(BaseModel):
    id: str
    user_id: str
    message: str
    status: NotificationStatus = NotificationStatus.PENDING
    attempts: list[DeliveryAttempt] = []
    created_at: datetime = datetime.now()

    def add_attempt(
        self, channel: str, status: NotificationStatus, error: str | None = None
    ):
        attempt = DeliveryAttempt(channel=channel, status=status, error=error)
        self.attempts.append(attempt)

        if status == NotificationStatus.DELIVERED:
            self.status = NotificationStatus.DELIVERED
        elif all(a.status == NotificationStatus.FAILED for a in self.attempts):
            self.status = NotificationStatus.FAILED
