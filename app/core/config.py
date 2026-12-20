from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = (
        "postgresql+psycopg://youlogix:change-me-for-local-development"
        "@localhost:5432/youlogix"
    )
    chatbot_api_url: str = "http://127.0.0.1:8002/v1/chat/completions"
    chatbot_model: str = "support-client"
    chatbot_timeout_seconds: float = 60.0


settings = Settings()
