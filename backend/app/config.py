"""Settings, read from environment variables or the backend/.env file."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://localhost:5432/unitrade"
    secret_key: str = "dev-secret-change-me"
    email_domain: str = "northsouth.edu"      # only university emails may register (FR1)
    upload_dir: str = "uploads"               # item photos are saved in this folder
    max_photo_mb: int = 5
    max_photos: int = 5


settings = Settings()
