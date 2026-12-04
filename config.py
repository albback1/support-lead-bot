"""Environment configuration. Offline demo is the safe default."""
from typing import Literal
from pydantic import SecretStr, model_validator, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

LIMIT_TEXT_MESSAGE = 3500

class Settings(BaseSettings):
    MODE: Literal["demo", "telegram"] = "demo"
    BOT_TOKEN: SecretStr = SecretStr("")
    ADMIN_ID: int = 0
    GROUP_ID_CHAT: int | None = None
    GROUP_ID_LEAD: int | None = None
    DB_BACKEND: Literal["sqlite", "postgres"] = "sqlite"
    SQLITE_PATH: str = "demo.db"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "demo"
    DB_PASS: SecretStr = SecretStr("")
    DB_NAME: str = "support_lead_bot"
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="forbid")

    @field_validator("GROUP_ID_CHAT", "GROUP_ID_LEAD", mode="before")
    @classmethod
    def empty_group_id(cls, value):
        return None if value == "" else value

    @model_validator(mode="after")
    def validate_live_config(self):
        if self.MODE == "telegram":
            if not self.BOT_TOKEN.get_secret_value() or self.ADMIN_ID <= 0:
                raise ValueError("Telegram mode requires BOT_TOKEN and a positive ADMIN_ID")
            if any(v is None or v >= 0
                   for v in (self.GROUP_ID_CHAT, self.GROUP_ID_LEAD)):
                raise ValueError("Telegram mode requires your own negative group IDs")
        if self.DB_BACKEND == "postgres" and not self.DB_PASS.get_secret_value():
            raise ValueError("PostgreSQL requires DB_PASS")
        return self

    @property
    def database_url(self):
        if self.DB_BACKEND == "sqlite":
            return URL.create("sqlite+aiosqlite", database=self.SQLITE_PATH)
        return URL.create("postgresql+asyncpg", username=self.DB_USER,
                          password=self.DB_PASS.get_secret_value(), host=self.DB_HOST,
                          port=self.DB_PORT, database=self.DB_NAME)

settings = Settings()
BOT_TOKEN = settings.BOT_TOKEN.get_secret_value()
ADMIN_ID = settings.ADMIN_ID
GROUP_ID_CHAT = -1 if settings.MODE == "demo" else settings.GROUP_ID_CHAT
GROUP_ID_LEAD = -2 if settings.MODE == "demo" else settings.GROUP_ID_LEAD
