"""
Abstract interfaces for Voice AI providers (ASR and TTS).
Provider-agnostic design to support Sarvam, Bhashini, Google, Whisper, etc.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any

from app.models import Language


class AudioFormat(str, Enum):
    """Supported audio formats."""
    WAV = "wav"
    MP3 = "mp3"
    OGG = "ogg"
    PCM = "pcm"
    WEBM = "webm"


@dataclass
class TranscriptionResult:
    """Result from ASR transcription."""
    text: str
    confidence: float
    language: Language | None = None
    words: list[dict[str, Any]] | None = None  # Word-level timestamps if available
    duration_ms: int | None = None
    raw_response: dict | None = None


@dataclass
class SynthesisResult:
    """Result from TTS synthesis."""
    audio_data: bytes
    audio_format: AudioFormat
    duration_ms: int | None = None
    sample_rate: int = 16000
    raw_response: dict | None = None


class ASRProvider(ABC):
    """
    Abstract base class for Automatic Speech Recognition providers.
    Implementations: Sarvam, Bhashini, Google, Whisper
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name."""
        pass

    @property
    @abstractmethod
    def supported_languages(self) -> list[Language]:
        """Return list of supported languages."""
        pass

    @abstractmethod
    async def transcribe(
        self,
        audio_data: bytes,
        language: Language,
        audio_format: AudioFormat = AudioFormat.WAV,
        sample_rate: int = 16000,
        **kwargs,
    ) -> TranscriptionResult:
        """
        Transcribe audio to text.

        Args:
            audio_data: Raw audio bytes
            language: Target language for transcription
            audio_format: Format of the audio data
            sample_rate: Audio sample rate in Hz
            **kwargs: Provider-specific options

        Returns:
            TranscriptionResult with transcribed text and confidence
        """
        pass

    @abstractmethod
    async def transcribe_streaming(
        self,
        audio_stream,
        language: Language,
        **kwargs,
    ):
        """
        Stream audio for real-time transcription.

        Args:
            audio_stream: Async iterator yielding audio chunks
            language: Target language
            **kwargs: Provider-specific options

        Yields:
            Partial TranscriptionResult as transcription progresses
        """
        pass

    async def health_check(self) -> bool:
        """Check if the provider is available."""
        return True


class TTSProvider(ABC):
    """
    Abstract base class for Text-to-Speech providers.
    Implementations: Sarvam, Bhashini, Google, Coqui
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name."""
        pass

    @property
    @abstractmethod
    def supported_languages(self) -> list[Language]:
        """Return list of supported languages."""
        pass

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        language: Language,
        voice: str | None = None,
        audio_format: AudioFormat = AudioFormat.WAV,
        speaking_rate: float = 1.0,
        **kwargs,
    ) -> SynthesisResult:
        """
        Synthesize text to speech.

        Args:
            text: Text to convert to speech
            language: Language of the text
            voice: Voice ID (provider-specific)
            audio_format: Desired output format
            speaking_rate: Speech rate (0.5 to 2.0, 1.0 is normal)
            **kwargs: Provider-specific options

        Returns:
            SynthesisResult with audio data
        """
        pass

    @abstractmethod
    def get_available_voices(self, language: Language) -> list[dict[str, str]]:
        """
        Get available voices for a language.

        Returns:
            List of voice info dicts with 'id' and 'name' keys
        """
        pass

    async def health_check(self) -> bool:
        """Check if the provider is available."""
        return True
