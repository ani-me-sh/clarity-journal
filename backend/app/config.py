import sys

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Real environment variables win over backend/.env (that's how Render passes them in prod).
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongodb_uri: str = Field(min_length=1)
    mongodb_db: str = "clarity"

    jwt_secret: str = Field(min_length=32)
    access_token_minutes: int = Field(default=15, ge=1)
    refresh_token_days: int = Field(default=14, ge=1)
    cookie_secure: bool = False  # true in production (HTTPS only)
    app_origin: str = "http://localhost:5173"  # where the browser app lives; checked on refresh/logout

    ollama_base_url: str = "http://127.0.0.1:11434"
    llm_extract_model: str = Field(min_length=1)  # an Ollama tag from `ollama list`, e.g. qwen3:8b
    llm_coach_model: str = Field(min_length=1)
    llm_timeout_seconds: int = Field(default=180, ge=5)  # the first call also loads the model into VRAM

    daily_analyses_per_user: int = Field(default=20, ge=1)


def load_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        names = ", ".join(str(err["loc"][0]).upper() for err in exc.errors())
        sys.exit(f"[config] Missing or invalid settings: {names}. Check backend/.env against backend/.env.example.")


settings = load_settings()
