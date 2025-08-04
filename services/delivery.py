import smtplib
from typing import Optional
import requests

from models.notification import NotificationStatus


class DeliveryGateway:
    def __init__(self):
        self.smtp_config = {
            "host": "smtp.example.com",
            "port": 587,
            "username": "user@example.com",
            "password": "password",
        }

        self.sms_config = {
            "api_url": "https://sms-gateway.example.com/api",
            "api_key": "sms-api-key",
        }

        self.telegram_config = {
            "bot_token": "telegram-bot-token",
            "api_url": "https://api.telegram.org",
        }

    async def send_email(
        self, email: str, message: str
    ) -> tuple[NotificationStatus, Optional[str]]:
        try:
            with smtplib.SMTP(
                self.smtp_config["host"], self.smtp_config["port"]
            ) as server:
                server.starttls()
                server.login(self.smtp_config["username"], self.smtp_config["password"])
                server.sendmail(
                    self.smtp_config["username"],
                    email,
                    f"Subject: Notification\n\n{message}",
                )

                return NotificationStatus.DELIVERED, None
        except Exception as e:
            return NotificationStatus.FAILED, str(e)

    async def send_sms(
        self, phone: str, message: str
    ) -> tuple[NotificationStatus, Optional[str]]:
        try:
            response = requests.post(
                f"{self.sms_config['api_url']}/send",
                json={
                    "phone": phone,
                    "message": message,
                },
                headers={"Authorization": f"Bearer {self.sms_config['api_key']}"},
            )
            response.raise_for_status()
            return NotificationStatus.DELIVERED, None

        except Exception as e:
            return NotificationStatus.FAILED, str(e)

    async def send_telegram(
        self, telegram_id: str, message: str
    ) -> tuple[NotificationStatus, Optional[str]]:
        try:
            response = requests.post(
                f"{self.telegram_config['api_url']}/bot{self.telegram_config['bot_token']}/sendMessage",
                json={
                    "chat_id": telegram_id,
                    "message": message,
                },
            )
            response.raise_for_status()
            return NotificationStatus.DELIVERED, None
        except Exception as e:
            return NotificationStatus.FAILED, str(e)

    async def deliver(
        self, channel: str, target: str, message: str
    ) -> tuple[NotificationStatus, Optional[str]]:
        if channel == "email":
            return await self.send_email(
                email=target,
                message=message,
            )
        elif channel == "sms":
            return await self.send_sms(
                phone=target,
                message=message,
            )
        elif channel == "telegram":
            return await self.send_telegram(
                telegram_id=target,
                message=message,
            )
        else:
            return NotificationStatus.FAILED, f"Unknown channel: {channel}"
