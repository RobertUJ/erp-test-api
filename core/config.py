from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", extra="ignore")

    database_url: str = "sqlite:///./app.db"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Singleton fake to get settings instance (cached)
    """

    return Settings()
