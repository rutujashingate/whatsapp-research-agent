import os
from pydantic import BaseSettings, Field, AnyUrl


class Settings(BaseSettings):
    database_url: AnyUrl = Field(..., env="DATABASE_URL")
    redis_url: str = Field(..., env="REDIS_URL")
    openai_api_key: str = Field(None, env="OPENAI_API_KEY")
    whatsapp_access_token: str = Field(None, env="WHATSAPP_ACCESS_TOKEN")
    whatsapp_phone_number_id: str = Field(None, env="WHATSAPP_PHONE_NUMBER_ID")
    whatsapp_verify_token: str = Field(None, env="WHATSAPP_VERIFY_TOKEN")
    app_base_url: str = Field("http://localhost:8000", env="APP_BASE_URL")
    default_timezone: str = Field("UTC", env="DEFAULT_TIMEZONE")

    class Config:
        env_file = os.getenv("ENV_FILE", ".env")
        env_file_encoding = "utf-8"


settings = Settings()
