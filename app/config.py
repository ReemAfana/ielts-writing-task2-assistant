from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key: str
    api_key: str = "dev-secret-key"
    model_name: str = "qwen/qwen3.8-27b"
    max_tokens: int = 5000
    max_essay_chars: int = 3000
    rate_limit_per_minute: int = 10

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()