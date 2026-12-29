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
    test_database_url: str | None = None
    chatbot_api_url: str = "http://127.0.0.1:8002/v1/chat/completions"
    chatbot_model: str = "support-client"
    chatbot_timeout_seconds: float = 60.0
    jwt_secret_key: str
    jwt_algorithm: str
    access_token_expire_minutes: int


settings = Settings()
