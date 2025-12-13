from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_file_encoding="utf-8")

    # Google Gemini API
    GOOGLE_API_KEY: str

    # Qdrant Vector Database
    QDRANT_API_KEY: str | None
    QDRANT_URL: str
    QDRANT_PORT: str = "6333"
    QDRANT_HOST: str | None = None

    # Supabase (for structured data)
    SUPABASE_URL: str | None = None
    SUPABASE_ANON_KEY: str | None = None

    # Gemini Models
    TEXT_MODEL_NAME: str = "gemini-1.5-flash"
    SMALL_TEXT_MODEL_NAME: str = "gemini-1.5-flash"
    STT_MODEL_NAME: str = "gemini-1.5-flash"
    TTS_MODEL_NAME: str = "gemini-1.5-flash"
    ITT_MODEL_NAME: str = "gemini-1.5-flash"

    # Memory Configuration
    MEMORY_TOP_K: int = 3
    ROUTER_MESSAGES_TO_ANALYZE: int = 3
    TOTAL_MESSAGES_SUMMARY_TRIGGER: int = 20
    TOTAL_MESSAGES_AFTER_SUMMARY: int = 5

    SHORT_TERM_MEMORY_DB_PATH: str = "/app/data/memory.db"


settings = Settings()
