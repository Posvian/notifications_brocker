from pydantic import BaseModel, EmailStr
from typing import Optional


class User(BaseModel):
    id: str
    name: str
    email: EmailStr | None = None
    phone: str | None = None
    telegram_id: str | None = None
    notification_preferences: list[str] = ["telegram", "email", "sms"]

    def get_channels_sequence(self) -> list[str]:
        return self.notification_preferences or ["telegram", "email", "sms"]
