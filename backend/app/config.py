import sys

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Real environment variables win over backend/.env (that's how Render passes them in prod).
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongodb_uri: str = Field(min_length=1)
    mongodb_db: str = "clarity"

    jwt_secret: str = Field(min_length=32)
    access_token_minutes: int = Field(default=60, ge=1)


def load_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        names = ", ".join(str(err["loc"][0]).upper() for err in exc.errors())
        sys.exit(f"[config] Missing or invalid settings: {names}. Check backend/.env against backend/.env.example.")


settings = load_settings()
