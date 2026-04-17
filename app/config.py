"""
Configuration management for the Image Generator API.
Loads settings from environment variables via pydantic-settings.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os


class Settings(BaseSettings):
    """
    Application configuration class.
    All settings are loaded from environment variables.
    """

    # Application
    app_env: str = Field(default="development", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # API Keys
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    freepik_api_key: str = Field(default="", alias="FREEPIK_API_KEY")

    # Storage
    storage_dir: str = Field(default="./storage", alias="STORAGE_DIR")

    # OpenAI Configuration
    openai_model: str = Field(default="gpt-4", alias="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.7, alias="OPENAI_TEMPERATURE")

    # Freepik Configuration
    freepik_api_url: str = Field(
        default="https://api.freepik.com/v1/", alias="FREEPIK_API_URL"
    )
    freepik_max_results: int = Field(default=1, alias="FREEPIK_MAX_RESULTS")

    # Database (for future use)
    database_url: str = Field(default="sqlite:///./app.db", alias="DATABASE_URL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def __init__(self, **data):
        super().__init__(**data)
        # Create storage directory if it doesn't exist
        os.makedirs(self.storage_dir, exist_ok=True)


# Global settings instance
settings = Settings()
