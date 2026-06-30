from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Root directory (stackzen/)
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings loaded from the .env file."""

    database_url: str
    redis_url: str

    gemini_api_key: str = ""

    github_client_id: str = ""
    github_client_secret: str = ""

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()