"""
Sarvam AI Voice Provider Implementation.
Sarvam specializes in Indian language ASR and TTS.
"""

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logging import get_logger
from app.models import Language
from app.services.voice.base import (
    ASRProvider,
    TTSProvider,
    AudioFormat,
    TranscriptionResult,
    SynthesisResult,
)

logger = get_logger(__name__)


# Sarvam language codes mapping
SARVAM_LANGUAGE_MAP = {
    Language.KANNADA: "kn-IN",
    Language.HINDI: "hi-IN",
    Language.MARATHI: "mr-IN",
    Language.TELUGU: "te-IN",
    Language.TAMIL: "ta-IN",
    Language.ENGLISH: "en-IN",
}

# Sarvam voice IDs
SARVAM_VOICES = {
    Language.KANNADA: [{"id": "meera", "name": "Meera (Female)"}],
    Language.HINDI: [{"id": "meera", "name": "Meera (Female)"}, {"id": "arvind", "name": "Arvind (Male)"}],
    Language.MARATHI: [{"id": "meera", "name": "Meera (Female)"}],
    Language.TELUGU: [{"id": "meera", "name": "Meera (Female)"}],
    Language.TAMIL: [{"id": "meera", "name": "Meera (Female)"}],
    Language.ENGLISH: [{"id": "meera", "name": "Meera (Female)"}, {"id": "arvind", "name": "Arvind (Male)"}],
}


class SarvamASR(ASRProvider):
    """Sarvam AI ASR implementation for Indian languages."""

    def __init__(
        self,
        api_key: str | None = None,
        api_url: str | None = None,
    ):
        self.api_key = api_key or settings.sarvam_api_key
        self.api_url = api_url or settings.sarvam_api_url
        self._client: httpx.AsyncClient | None = None

    @property
    def provider_name(self) -> str:
        return "sarvam"

    @property
    def supported_languages(self) -> list[Language]:
        return list(SARVAM_LANGUAGE_MAP.keys())

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                timeout=settings.asr_timeout,
            )
        return self._client

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def transcribe(
        self,
        audio_data: bytes,
        language: Language,
        audio_format: AudioFormat = AudioFormat.WAV,
        sample_rate: int = 16000,
        **kwargs,
    ) -> TranscriptionResult:
        """Transcribe audio using Sarvam ASR API."""
        client = await self._get_client()
        lang_code = SARVAM_LANGUAGE_MAP.get(language, "hi-IN")

        logger.info(
            "sarvam_asr_request",
            language=lang_code,
            audio_size=len(audio_data),
            format=audio_format.value,
        )

        try:
            # Sarvam expects multipart form data
            files = {"file": ("audio.wav", audio_data, f"audio/{audio_format.value}")}
            data = {
                "language_code": lang_code,
                "model": kwargs.get("model", "saarika:v2"),
            }

            response = await client.post("/speech-to-text", files=files, data=data)
            response.raise_for_status()

            result = response.json()

            return TranscriptionResult(
                text=result.get("transcript", ""),
                confidence=result.get("confidence", 0.0),
                language=language,
                duration_ms=result.get("duration_ms"),
                raw_response=result,
            )

        except httpx.HTTPStatusError as e:
            logger.error("sarvam_asr_error", status=e.response.status_code, error=str(e))
            raise
        except Exception as e:
            logger.error("sarvam_asr_error", error=str(e))
            raise

    async def transcribe_streaming(
        self,
        audio_stream,
        language: Language,
        **kwargs,
    ):
        """Streaming transcription - falls back to batch for Sarvam."""
        # Collect all audio chunks
        audio_chunks = []
        async for chunk in audio_stream:
            audio_chunks.append(chunk)

        # Process as single batch
        audio_data = b"".join(audio_chunks)
        result = await self.transcribe(audio_data, language, **kwargs)
        yield result

    async def health_check(self) -> bool:
        """Check Sarvam API availability."""
        try:
            client = await self._get_client()
            # Simple health check - adjust based on actual API
            response = await client.get("/health")
            return response.status_code == 200
        except Exception:
            return False

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None


class SarvamTTS(TTSProvider):
    """Sarvam AI TTS implementation for Indian languages."""

    def __init__(
        self,
        api_key: str | None = None,
        api_url: str | None = None,
    ):
        self.api_key = api_key or settings.sarvam_api_key
        self.api_url = api_url or settings.sarvam_api_url
        self._client: httpx.AsyncClient | None = None

    @property
    def provider_name(self) -> str:
        return "sarvam"

    @property
    def supported_languages(self) -> list[Language]:
        return list(SARVAM_LANGUAGE_MAP.keys())

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                timeout=settings.tts_timeout,
            )
        return self._client

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def synthesize(
        self,
        text: str,
        language: Language,
        voice: str | None = None,
        audio_format: AudioFormat = AudioFormat.WAV,
        speaking_rate: float = 1.0,
        **kwargs,
    ) -> SynthesisResult:
        """Synthesize speech using Sarvam TTS API."""
        client = await self._get_client()
        lang_code = SARVAM_LANGUAGE_MAP.get(language, "hi-IN")

        # Default voice selection
        if voice is None:
            voices = SARVAM_VOICES.get(language, [{"id": "meera"}])
            voice = voices[0]["id"]

        logger.info(
            "sarvam_tts_request",
            language=lang_code,
            voice=voice,
            text_length=len(text),
        )

        try:
            payload = {
                "text": text,
                "language_code": lang_code,
                "speaker": voice,
                "model": kwargs.get("model", "bulbul:v1"),
                "pitch": kwargs.get("pitch", 0),
                "pace": speaking_rate,
                "loudness": kwargs.get("loudness", 1.5),
                "enable_preprocessing": kwargs.get("enable_preprocessing", True),
            }

            response = await client.post("/text-to-speech", json=payload)
            response.raise_for_status()

            # Sarvam returns base64 encoded audio or raw bytes
            result = response.json()

            # Decode base64 if needed
            import base64
            audio_base64 = result.get("audio", "")
            audio_data = base64.b64decode(audio_base64)

            return SynthesisResult(
                audio_data=audio_data,
                audio_format=AudioFormat.WAV,
                duration_ms=result.get("duration_ms"),
                sample_rate=result.get("sample_rate", 22050),
                raw_response=result,
            )

        except httpx.HTTPStatusError as e:
            logger.error("sarvam_tts_error", status=e.response.status_code, error=str(e))
            raise
        except Exception as e:
            logger.error("sarvam_tts_error", error=str(e))
            raise

    def get_available_voices(self, language: Language) -> list[dict[str, str]]:
        """Get available Sarvam voices for a language."""
        return SARVAM_VOICES.get(language, [])

    async def health_check(self) -> bool:
        """Check Sarvam API availability."""
        try:
            client = await self._get_client()
            response = await client.get("/health")
            return response.status_code == 200
        except Exception:
            return False

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None
