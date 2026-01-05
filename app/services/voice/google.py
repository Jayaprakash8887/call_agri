"""
Google Cloud Voice Provider Implementation.
Google Cloud Speech-to-Text and Text-to-Speech APIs.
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


# Google language codes mapping
GOOGLE_LANGUAGE_MAP = {
    Language.KANNADA: "kn-IN",
    Language.HINDI: "hi-IN",
    Language.MARATHI: "mr-IN",
    Language.TELUGU: "te-IN",
    Language.TAMIL: "ta-IN",
    Language.ENGLISH: "en-IN",
}

# Google TTS voices for Indian languages
GOOGLE_VOICES = {
    Language.KANNADA: [
        {"id": "kn-IN-Standard-A", "name": "Standard A (Female)"},
        {"id": "kn-IN-Standard-B", "name": "Standard B (Male)"},
        {"id": "kn-IN-Wavenet-A", "name": "Wavenet A (Female)"},
        {"id": "kn-IN-Wavenet-B", "name": "Wavenet B (Male)"},
    ],
    Language.HINDI: [
        {"id": "hi-IN-Standard-A", "name": "Standard A (Female)"},
        {"id": "hi-IN-Standard-B", "name": "Standard B (Male)"},
        {"id": "hi-IN-Wavenet-A", "name": "Wavenet A (Female)"},
        {"id": "hi-IN-Wavenet-B", "name": "Wavenet B (Male)"},
    ],
    Language.MARATHI: [
        {"id": "mr-IN-Standard-A", "name": "Standard A (Female)"},
        {"id": "mr-IN-Standard-B", "name": "Standard B (Male)"},
    ],
    Language.TELUGU: [
        {"id": "te-IN-Standard-A", "name": "Standard A (Female)"},
        {"id": "te-IN-Standard-B", "name": "Standard B (Male)"},
    ],
    Language.TAMIL: [
        {"id": "ta-IN-Standard-A", "name": "Standard A (Female)"},
        {"id": "ta-IN-Standard-B", "name": "Standard B (Male)"},
        {"id": "ta-IN-Wavenet-A", "name": "Wavenet A (Female)"},
        {"id": "ta-IN-Wavenet-B", "name": "Wavenet B (Male)"},
    ],
    Language.ENGLISH: [
        {"id": "en-IN-Standard-A", "name": "Standard A (Female)"},
        {"id": "en-IN-Standard-B", "name": "Standard B (Male)"},
        {"id": "en-IN-Wavenet-A", "name": "Wavenet A (Female)"},
        {"id": "en-IN-Wavenet-B", "name": "Wavenet B (Male)"},
    ],
}


class GoogleASR(ASRProvider):
    """Google Cloud Speech-to-Text implementation."""

    def __init__(self, credentials_path: str | None = None):
        self.credentials_path = credentials_path or settings.google_application_credentials
        self._client: httpx.AsyncClient | None = None
        self._access_token: str | None = None

    @property
    def provider_name(self) -> str:
        return "google"

    @property
    def supported_languages(self) -> list[Language]:
        return list(GOOGLE_LANGUAGE_MAP.keys())

    async def _get_access_token(self) -> str:
        """Get OAuth2 access token from service account credentials."""
        # In production, use google-auth library
        # This is a simplified placeholder
        if self._access_token:
            return self._access_token

        # For now, assume token is provided via environment
        # In production, implement proper OAuth2 flow
        import os
        self._access_token = os.environ.get("GOOGLE_ACCESS_TOKEN", "")
        return self._access_token

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            token = await self._get_access_token()
            self._client = httpx.AsyncClient(
                base_url="https://speech.googleapis.com/v1",
                headers={
                    "Authorization": f"Bearer {token}",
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
        """Transcribe audio using Google Cloud Speech-to-Text."""
        import base64

        client = await self._get_client()
        lang_code = GOOGLE_LANGUAGE_MAP.get(language, "hi-IN")

        logger.info(
            "google_asr_request",
            language=lang_code,
            audio_size=len(audio_data),
        )

        try:
            # Map audio format to Google encoding
            encoding_map = {
                AudioFormat.WAV: "LINEAR16",
                AudioFormat.MP3: "MP3",
                AudioFormat.OGG: "OGG_OPUS",
                AudioFormat.WEBM: "WEBM_OPUS",
            }

            payload = {
                "config": {
                    "encoding": encoding_map.get(audio_format, "LINEAR16"),
                    "sampleRateHertz": sample_rate,
                    "languageCode": lang_code,
                    "enableAutomaticPunctuation": True,
                    "model": kwargs.get("model", "default"),
                },
                "audio": {
                    "content": base64.b64encode(audio_data).decode("utf-8"),
                },
            }

            response = await client.post("/speech:recognize", json=payload)
            response.raise_for_status()

            result = response.json()

            # Extract best result
            results = result.get("results", [])
            if results:
                alternative = results[0].get("alternatives", [{}])[0]
                transcript = alternative.get("transcript", "")
                confidence = alternative.get("confidence", 0.0)
            else:
                transcript = ""
                confidence = 0.0

            return TranscriptionResult(
                text=transcript,
                confidence=confidence,
                language=language,
                raw_response=result,
            )

        except httpx.HTTPStatusError as e:
            logger.error("google_asr_error", status=e.response.status_code, error=str(e))
            raise
        except Exception as e:
            logger.error("google_asr_error", error=str(e))
            raise

    async def transcribe_streaming(
        self,
        audio_stream,
        language: Language,
        **kwargs,
    ):
        """Streaming transcription using Google Cloud Speech-to-Text."""
        # Google supports true streaming, but requires gRPC
        # For HTTP, fall back to batch processing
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


class GoogleTTS(TTSProvider):
    """Google Cloud Text-to-Speech implementation."""

    def __init__(self, credentials_path: str | None = None):
        self.credentials_path = credentials_path or settings.google_application_credentials
        self._client: httpx.AsyncClient | None = None
        self._access_token: str | None = None

    @property
    def provider_name(self) -> str:
        return "google"

    @property
    def supported_languages(self) -> list[Language]:
        return list(GOOGLE_LANGUAGE_MAP.keys())

    async def _get_access_token(self) -> str:
        """Get OAuth2 access token."""
        if self._access_token:
            return self._access_token
        import os
        self._access_token = os.environ.get("GOOGLE_ACCESS_TOKEN", "")
        return self._access_token

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            token = await self._get_access_token()
            self._client = httpx.AsyncClient(
                base_url="https://texttospeech.googleapis.com/v1",
                headers={
                    "Authorization": f"Bearer {token}",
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
        """Synthesize speech using Google Cloud Text-to-Speech."""
        import base64

        client = await self._get_client()
        lang_code = GOOGLE_LANGUAGE_MAP.get(language, "hi-IN")

        # Default voice selection
        if voice is None:
            voices = GOOGLE_VOICES.get(language, [])
            voice = voices[0]["id"] if voices else f"{lang_code}-Standard-A"

        logger.info(
            "google_tts_request",
            language=lang_code,
            voice=voice,
            text_length=len(text),
        )

        try:
            # Map audio format to Google encoding
            encoding_map = {
                AudioFormat.WAV: "LINEAR16",
                AudioFormat.MP3: "MP3",
                AudioFormat.OGG: "OGG_OPUS",
            }

            payload = {
                "input": {"text": text},
                "voice": {
                    "languageCode": lang_code,
                    "name": voice,
                },
                "audioConfig": {
                    "audioEncoding": encoding_map.get(audio_format, "LINEAR16"),
                    "speakingRate": speaking_rate,
                    "pitch": kwargs.get("pitch", 0.0),
                    "sampleRateHertz": kwargs.get("sample_rate", 22050),
                },
            }

            response = await client.post("/text:synthesize", json=payload)
            response.raise_for_status()

            result = response.json()
            audio_base64 = result.get("audioContent", "")
            audio_data = base64.b64decode(audio_base64)

            return SynthesisResult(
                audio_data=audio_data,
                audio_format=audio_format,
                sample_rate=kwargs.get("sample_rate", 22050),
                raw_response=result,
            )

        except httpx.HTTPStatusError as e:
            logger.error("google_tts_error", status=e.response.status_code, error=str(e))
            raise
        except Exception as e:
            logger.error("google_tts_error", error=str(e))
            raise

    def get_available_voices(self, language: Language) -> list[dict[str, str]]:
        """Get available Google voices for a language."""
        return GOOGLE_VOICES.get(language, [])

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None
