"""Voice services module exports."""

from app.services.voice.base import (
    ASRProvider,
    TTSProvider,
    AudioFormat,
    TranscriptionResult,
    SynthesisResult,
)
from app.services.voice.factory import (
    VoiceProviderFactory,
    get_asr,
    get_tts,
)
from app.services.voice.sarvam import SarvamASR, SarvamTTS
from app.services.voice.bhashini import BhashiniASR, BhashiniTTS
from app.services.voice.google import GoogleASR, GoogleTTS

__all__ = [
    # Base classes
    "ASRProvider",
    "TTSProvider",
    "AudioFormat",
    "TranscriptionResult",
    "SynthesisResult",
    # Factory
    "VoiceProviderFactory",
    "get_asr",
    "get_tts",
    # Implementations
    "SarvamASR",
    "SarvamTTS",
    "BhashiniASR",
    "BhashiniTTS",
    "GoogleASR",
    "GoogleTTS",
]
