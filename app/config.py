from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+asyncpg://beacon:beacon@localhost:5433/beacon"
    redis_url: str = "redis://localhost:6380/0"

    deepseek_api_key: str = ""
    openai_api_key: str = ""

    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""

    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    public_base_url: str = ""
    app_base_url: str = "http://144.31.141.180"  # where the web app lives (in-app links)

    modal_token_id: str = ""
    modal_token_secret: str = ""

    oura_access_token: str = ""
    whoop_client_id: str = ""
    whoop_client_secret: str = ""

    presenter_phone: str = ""
    demo_mode: bool = True

    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    realtime_model: str = "gpt-realtime"  # override to gpt-realtime-2.1 / -mini via env
    realtime_voice: str = "cedar"
    vad_threshold: float = 0.4      # lower = more sensitive to the caller's voice (0.3–0.6)
    vad_silence_ms: int = 420       # silence before the caller's turn is considered done

    models_dir: str = "models"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
