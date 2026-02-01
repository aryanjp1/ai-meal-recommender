"""
Application configuration.

Loads settings from environment variables with sensible defaults.
Real production apps need this separation.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings loaded from environment.

    Why Pydantic Settings?
    - Type validation
    - Easy testing (can override in tests)
    - Clear documentation of required env vars
    """

    # Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "meal_recommender"

    # Application
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_PORT: int = 8000

    # Security
    SECRET_KEY: str = "dev-secret-key-change-in-production"

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def database_url(self) -> str:
        """
        Construct MySQL connection URL.

        Format: mysql+pymysql://user:password@host:port/database
        """
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"


# Singleton instance
settings = Settings()
