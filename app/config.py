from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Учёт заказов кофейни"
    default_page_size: int = Field(10, ge=1)
    max_page_size: int = Field(50, ge=1)


@lru_cache
def get_settings() -> Settings:
    return Settings()
