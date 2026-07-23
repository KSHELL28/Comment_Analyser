import os
from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    FLASK_ENV: str = "development"
    SECRET_KEY: str = "dev-secret-key-change-in-production"

    # MySQL Database Config
    DB_USER: str = "safecomments"
    DB_PASSWORD: str = "safecomments"
    DB_HOST: str = "mysql"
    DB_PORT: int = 3306
    DB_NAME: str = "safecomments"

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SQLALCHEMY_ENGINE_OPTIONS: dict = {
        "pool_size": 10,
        "max_overflow": 20,
        "pool_recycle": 1800,
        "pool_pre_ping": True,
    }

    # AI Settings
    GEMINI_API_KEY: str | None = None
    ANALYSIS_THREAD_POOL_SIZE: int = 2
    MAX_UPLOAD_SIZE_MB: int = 10

    # HuggingFace cache
    TRANSFORMERS_CACHE: str = "/app/.cache/huggingface"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
