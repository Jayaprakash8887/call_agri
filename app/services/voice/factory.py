"""
Voice Provider Factory.
Creates and manages voice provider instances based on configuration.
"""

from typing import Literal

from app.core.config import settings
from app.core.logging import get_logger
from app.services.voice.base import ASRProvider, TTSProvider
from app.services.voice.sarvam import SarvamASR, SarvamTTS
from app.services.voice.bhashini import BhashiniASR, BhashiniTTS
from app.services.voice.google import GoogleASR, GoogleTTS

logger = get_logger(__name__)


ASRProviderType = Literal["sarvam", "bhashini", "google", "whisper"]
TTSProviderType = Literal["sarvam", "bhashini", "google", "coqui"]


class VoiceProviderFactory:
    """
    Factory for creating voice provider instances.
    Supports runtime provider switching based on configuration.
    """

    _asr_providers: dict[str, type[ASRProvider]] = {
        "sarvam": SarvamASR,
        "bhashini": BhashiniASR,
        "google": GoogleASR,
        # "whisper": WhisperASR,  # Add when implementing local Whisper
    }

    _tts_providers: dict[str, type[TTSProvider]] = {
        "sarvam": SarvamTTS,
        "bhashini": BhashiniTTS,
        "google": GoogleTTS,
        # "coqui": CoquiTTS,  # Add when implementing local Coqui
    }

    # Singleton instances for connection reuse
    _asr_instances: dict[str, ASRProvider] = {}
    _tts_instances: dict[str, TTSProvider] = {}

    @classmethod
    def get_asr_provider(
        cls,
        provider: ASRProviderType | None = None,
    ) -> ASRProvider:
        """
        Get an ASR provider instance.

        Args:
            provider: Provider name. Uses settings.asr_provider if not specified.

        Returns:
            ASRProvider instance
        """
        provider = provider or settings.asr_provider

        if provider not in cls._asr_providers:
            raise ValueError(f"Unknown ASR provider: {provider}")

        # Return cached instance or create new one
        if provider not in cls._asr_instances:
            logger.info("creating_asr_provider", provider=provider)
            cls._asr_instances[provider] = cls._asr_providers[provider]()

        return cls._asr_instances[provider]

    @classmethod
    def get_tts_provider(
        cls,
        provider: TTSProviderType | None = None,
    ) -> TTSProvider:
        """
        Get a TTS provider instance.

        Args:
            provider: Provider name. Uses settings.tts_provider if not specified.

        Returns:
            TTSProvider instance
        """
        provider = provider or settings.tts_provider

        if provider not in cls._tts_providers:
            raise ValueError(f"Unknown TTS provider: {provider}")

        # Return cached instance or create new one
        if provider not in cls._tts_instances:
            logger.info("creating_tts_provider", provider=provider)
            cls._tts_instances[provider] = cls._tts_providers[provider]()

        return cls._tts_instances[provider]

    @classmethod
    def register_asr_provider(
        cls,
        name: str,
        provider_class: type[ASRProvider],
    ) -> None:
        """Register a custom ASR provider."""
        cls._asr_providers[name] = provider_class
        logger.info("registered_asr_provider", name=name)

    @classmethod
    def register_tts_provider(
        cls,
        name: str,
        provider_class: type[TTSProvider],
    ) -> None:
        """Register a custom TTS provider."""
        cls._tts_providers[name] = provider_class
        logger.info("registered_tts_provider", name=name)

    @classmethod
    async def close_all(cls) -> None:
        """Close all provider connections."""
        for provider in cls._asr_instances.values():
            if hasattr(provider, "close"):
                await provider.close()

        for provider in cls._tts_instances.values():
            if hasattr(provider, "close"):
                await provider.close()

        cls._asr_instances.clear()
        cls._tts_instances.clear()
        logger.info("closed_all_voice_providers")

    @classmethod
    def list_available_providers(cls) -> dict[str, list[str]]:
        """List all available providers."""
        return {
            "asr": list(cls._asr_providers.keys()),
            "tts": list(cls._tts_providers.keys()),
        }


# Convenience functions
def get_asr(provider: ASRProviderType | None = None) -> ASRProvider:
    """Get ASR provider - shorthand for VoiceProviderFactory.get_asr_provider."""
    return VoiceProviderFactory.get_asr_provider(provider)


def get_tts(provider: TTSProviderType | None = None) -> TTSProvider:
    """Get TTS provider - shorthand for VoiceProviderFactory.get_tts_provider."""
    return VoiceProviderFactory.get_tts_provider(provider)
