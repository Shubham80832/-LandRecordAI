from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "LandRecord AI"
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'landrecord.db').as_posix()}"
    upload_dir: str = str(BACKEND_DIR / "storage" / "uploads")
    auto_accept_threshold: float = 0.85
    cors_origins: list[str] = ["http://localhost:5173"]
    tesseract_cmd: str | None = None


settings = Settings()
