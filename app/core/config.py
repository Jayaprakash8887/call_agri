"""
Application configuration using Pydantic Settings
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_env: Literal["development", "staging", "production"] = "development"
    app_debug: bool = False
    app_log_level: str = "INFO"

    # CORS
    cors_origins: list[str] = Field(default=["*"])

    # Database - DocumentDB (MongoDB on PostgreSQL)
    mongodb_uri: str = "mongodb://localhost:10260"
    mongodb_database: str = "voice_agri"

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_state_ttl: int = 3600  # 1 hour TTL for conversation state

    # LLM Provider Configuration
    llm_provider: Literal["openai", "anthropic", "sarvam", "azure", "cohere", "mistral"] = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str = ""

    # Sarvam AI
    sarvam_api_key: str = ""
    sarvam_api_url: str = "https://api.sarvam.ai/v1"

    # Voice AI - ASR
    asr_provider: Literal["sarvam", "bhashini", "google", "whisper"] = "sarvam"
    asr_api_key: str = ""
    asr_timeout: float = 10.0  # seconds

    # Voice AI - TTS
    tts_provider: Literal["sarvam", "bhashini", "google", "coqui"] = "sarvam"
    tts_api_key: str = ""
    tts_timeout: float = 10.0  # seconds

    # Bhashini Configuration
    bhashini_user_id: str = ""
    bhashini_api_key: str = ""
    bhashini_pipeline_id: str = ""

    # Google Cloud
    google_application_credentials: str = ""

    # Telephony
    telephony_provider: str = "exotel"
    telephony_api_key: str = ""
    telephony_api_secret: str = ""
    telephony_callback_url: str = ""

    # WhatsApp Business API
    whatsapp_api_url: str = "https://graph.facebook.com/v18.0"
    whatsapp_phone_number_id: str = ""
    whatsapp_access_token: str = ""

    # Telegram Bot
    telegram_bot_token: str = ""

    # Security
    secret_key: str = "change-me-in-production"
    api_key_header: str = "X-API-Key"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # Performance thresholds (from requirements)
    asr_latency_threshold: float = 2.0  # seconds
    tts_latency_threshold: float = 1.5  # seconds
    silence_timeout: float = 5.0  # seconds
    max_call_duration: int = 180  # 3 minutes target

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
