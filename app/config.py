import os

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = Field(validation_alias="DATABASE_URL")
    redis_url: str = Field(validation_alias="REDIS_URL")
    slack_bot_token: str | None = Field(default=None, validation_alias="SLACK_BOT_TOKEN")
    slack_signing_secret: str | None = Field(default=None, validation_alias="SLACK_SIGNING_SECRET")
    slack_app_token: str | None = Field(default=None, validation_alias="SLACK_APP_TOKEN")
    slack_bot_user_id: str | None = Field(default=None, validation_alias="SLACK_BOT_USER_ID")
    app_base_url: str = Field(default="http://localhost:8000", validation_alias="APP_BASE_URL")
    default_timezone: str = Field(default="UTC", validation_alias="DEFAULT_TIMEZONE")

    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", ".env"),
        env_file_encoding="utf-8",
    )


settings = Settings()
