from pydantic_settings import BaseSettings, SettingsConfigDict


class RabbitMQSettings(BaseSettings):
    host: str = "localhost"
    port: int = 5672
    user: str = "guest"
    password: str = "guest"

    max_retry_attempts: int = 3
    retry_delay: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


class Settings:
    rabbitmq_settings: RabbitMQSettings = RabbitMQSettings()


settings = Settings()
