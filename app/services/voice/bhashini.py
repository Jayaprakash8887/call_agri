"""
Bhashini Voice Provider Implementation.
Bhashini is India's national language translation platform.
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


# Bhashini language codes mapping
BHASHINI_LANGUAGE_MAP = {
    Language.KANNADA: "kn",
    Language.HINDI: "hi",
    Language.MARATHI: "mr",
    Language.TELUGU: "te",
    Language.TAMIL: "ta",
    Language.ENGLISH: "en",
}


class BhashiniASR(ASRProvider):
    """Bhashini ASR implementation for Indian languages."""

    def __init__(
        self,
        user_id: str | None = None,
        api_key: str | None = None,
        pipeline_id: str | None = None,
    ):
        self.user_id = user_id or settings.bhashini_user_id
        self.api_key = api_key or settings.bhashini_api_key
        self.pipeline_id = pipeline_id or settings.bhashini_pipeline_id
        self.api_url = "https://dhruva-api.bhashini.gov.in/services/inference/pipeline"
        self._client: httpx.AsyncClient | None = None

    @property
    def provider_name(self) -> str:
        return "bhashini"

    @property
    def supported_languages(self) -> list[Language]:
        return list(BHASHINI_LANGUAGE_MAP.keys())

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                headers={
                    "userID": self.user_id,
                    "ulcaApiKey": self.api_key,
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
        """Transcribe audio using Bhashini ASR API."""
        import base64

        client = await self._get_client()
        lang_code = BHASHINI_LANGUAGE_MAP.get(language, "hi")

        logger.info(
            "bhashini_asr_request",
            language=lang_code,
            audio_size=len(audio_data),
        )

        try:
            # Encode audio to base64
            audio_base64 = base64.b64encode(audio_data).decode("utf-8")

            payload = {
                "pipelineTasks": [
                    {
                        "taskType": "asr",
                        "config": {
                            "language": {"sourceLanguage": lang_code},
                            "serviceId": kwargs.get("service_id", ""),
                            "audioFormat": audio_format.value,
                            "samplingRate": sample_rate,
                        },
                    }
                ],
                "inputData": {
                    "audio": [{"audioContent": audio_base64}]
                },
            }

            response = await client.post(self.api_url, json=payload)
            response.raise_for_status()

            result = response.json()

            # Extract transcription from Bhashini response structure
            output = result.get("pipelineResponse", [{}])[0].get("output", [{}])[0]
            transcript = output.get("source", "")

            return TranscriptionResult(
                text=transcript,
                confidence=0.85,  # Bhashini doesn't always return confidence
                language=language,
                raw_response=result,
            )

        except httpx.HTTPStatusError as e:
            logger.error("bhashini_asr_error", status=e.response.status_code, error=str(e))
            raise
        except Exception as e:
            logger.error("bhashini_asr_error", error=str(e))
            raise

    async def transcribe_streaming(
        self,
        audio_stream,
        language: Language,
        **kwargs,
    ):
        """Streaming transcription - falls back to batch for Bhashini."""
        audio_chunks = []
        async for chunk in audio_stream:
            audio_chunks.append(chunk)

        audio_data = b"".join(audio_chunks)
        result = await self.transcribe(audio_data, language, **kwargs)
        yield result

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None


class BhashiniTTS(TTSProvider):
    """Bhashini TTS implementation for Indian languages."""

    def __init__(
        self,
        user_id: str | None = None,
        api_key: str | None = None,
        pipeline_id: str | None = None,
    ):
        self.user_id = user_id or settings.bhashini_user_id
        self.api_key = api_key or settings.bhashini_api_key
        self.pipeline_id = pipeline_id or settings.bhashini_pipeline_id
        self.api_url = "https://dhruva-api.bhashini.gov.in/services/inference/pipeline"
        self._client: httpx.AsyncClient | None = None

    @property
    def provider_name(self) -> str:
        return "bhashini"

    @property
    def supported_languages(self) -> list[Language]:
        return list(BHASHINI_LANGUAGE_MAP.keys())

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                headers={
                    "userID": self.user_id,
                    "ulcaApiKey": self.api_key,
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
        """Synthesize speech using Bhashini TTS API."""
        import base64

        client = await self._get_client()
        lang_code = BHASHINI_LANGUAGE_MAP.get(language, "hi")

        logger.info(
            "bhashini_tts_request",
            language=lang_code,
            text_length=len(text),
        )

        try:
            payload = {
                "pipelineTasks": [
                    {
                        "taskType": "tts",
                        "config": {
                            "language": {"sourceLanguage": lang_code},
                            "serviceId": kwargs.get("service_id", ""),
                            "gender": voice or "female",
                            "samplingRate": kwargs.get("sample_rate", 22050),
                        },
                    }
                ],
                "inputData": {
                    "input": [{"source": text}]
                },
            }

            response = await client.post(self.api_url, json=payload)
            response.raise_for_status()

            result = response.json()

            # Extract audio from Bhashini response
            output = result.get("pipelineResponse", [{}])[0].get("audio", [{}])[0]
            audio_base64 = output.get("audioContent", "")
            audio_data = base64.b64decode(audio_base64)

            return SynthesisResult(
                audio_data=audio_data,
                audio_format=AudioFormat.WAV,
                sample_rate=kwargs.get("sample_rate", 22050),
                raw_response=result,
            )

        except httpx.HTTPStatusError as e:
            logger.error("bhashini_tts_error", status=e.response.status_code, error=str(e))
            raise
        except Exception as e:
            logger.error("bhashini_tts_error", error=str(e))
            raise

    def get_available_voices(self, language: Language) -> list[dict[str, str]]:
        """Get available Bhashini voices for a language."""
        return [
            {"id": "female", "name": "Female Voice"},
            {"id": "male", "name": "Male Voice"},
        ]

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None
