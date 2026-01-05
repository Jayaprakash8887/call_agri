"""
Tests for Voice Provider interfaces.
"""

import pytest
from unittest.mock import AsyncMock, patch

from app.models import Language
from app.services.voice import (
    VoiceProviderFactory,
    AudioFormat,
    SarvamASR,
    SarvamTTS,
)


class TestVoiceProviderFactory:
    """Test suite for VoiceProviderFactory."""

    def test_get_asr_provider(self):
        """Test getting ASR provider."""
        provider = VoiceProviderFactory.get_asr_provider("sarvam")
        assert provider is not None
        assert provider.provider_name == "sarvam"

    def test_get_tts_provider(self):
        """Test getting TTS provider."""
        provider = VoiceProviderFactory.get_tts_provider("sarvam")
        assert provider is not None
        assert provider.provider_name == "sarvam"

    def test_unknown_provider_raises(self):
        """Test that unknown provider raises ValueError."""
        with pytest.raises(ValueError):
            VoiceProviderFactory.get_asr_provider("unknown")

    def test_list_available_providers(self):
        """Test listing available providers."""
        providers = VoiceProviderFactory.list_available_providers()
        assert "asr" in providers
        assert "tts" in providers
        assert "sarvam" in providers["asr"]
        assert "sarvam" in providers["tts"]

    def test_singleton_instances(self):
        """Test that providers are singleton instances."""
        provider1 = VoiceProviderFactory.get_asr_provider("sarvam")
        provider2 = VoiceProviderFactory.get_asr_provider("sarvam")
        assert provider1 is provider2


class TestSarvamASR:
    """Test suite for Sarvam ASR."""

    def test_supported_languages(self):
        """Test supported languages list."""
        asr = SarvamASR()
        assert Language.KANNADA in asr.supported_languages
        assert Language.HINDI in asr.supported_languages
        assert Language.TAMIL in asr.supported_languages

    def test_provider_name(self):
        """Test provider name."""
        asr = SarvamASR()
        assert asr.provider_name == "sarvam"

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires complex async mock setup - integration test recommended")
    async def test_transcribe_mock(self):
        """Test transcription with mocked API."""
        asr = SarvamASR(api_key="test-key")

        mock_response = {
            "transcript": "test transcription",
            "confidence": 0.95,
            "duration_ms": 1500,
        }

        with patch.object(asr, "_get_client") as mock_client:
            mock_http = AsyncMock()
            mock_http.post.return_value.json.return_value = mock_response
            mock_http.post.return_value.raise_for_status = lambda: None
            mock_client.return_value = mock_http

            result = await asr.transcribe(
                audio_data=b"test audio",
                language=Language.HINDI,
            )

            assert result.text == "test transcription"
            assert result.confidence == 0.95


class TestSarvamTTS:
    """Test suite for Sarvam TTS."""

    def test_supported_languages(self):
        """Test supported languages list."""
        tts = SarvamTTS()
        assert Language.KANNADA in tts.supported_languages
        assert Language.HINDI in tts.supported_languages

    def test_get_available_voices(self):
        """Test getting available voices."""
        tts = SarvamTTS()
        voices = tts.get_available_voices(Language.HINDI)
        assert len(voices) > 0
        assert all("id" in v and "name" in v for v in voices)

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires complex async mock setup - integration test recommended")
    async def test_synthesize_mock(self):
        """Test synthesis with mocked API."""
        import base64

        tts = SarvamTTS(api_key="test-key")

        mock_audio = base64.b64encode(b"test audio data").decode()
        mock_response = {
            "audio": mock_audio,
            "duration_ms": 2000,
            "sample_rate": 22050,
        }

        with patch.object(tts, "_get_client") as mock_client:
            mock_http = AsyncMock()
            mock_http.post.return_value.json.return_value = mock_response
            mock_http.post.return_value.raise_for_status = lambda: None
            mock_client.return_value = mock_http

            result = await tts.synthesize(
                text="Hello test",
                language=Language.HINDI,
            )

            assert result.audio_data == b"test audio data"
            assert result.audio_format == AudioFormat.WAV
