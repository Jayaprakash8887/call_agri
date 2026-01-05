"""
LLM Provider abstraction using LiteLLM.
Supports multiple LLM providers: OpenAI, Anthropic, Sarvam, Azure, Cohere, Mistral.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, AsyncIterator

import litellm
from litellm import acompletion

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class LLMResponse:
    """Response from LLM completion."""
    content: str
    model: str
    usage: dict[str, int] | None = None
    raw_response: Any = None


@dataclass
class LLMMessage:
    """Message for LLM conversation."""
    role: str  # "system", "user", "assistant"
    content: str


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name."""
        pass

    @abstractmethod
    async def complete(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs,
    ) -> LLMResponse:
        """
        Generate a completion from the LLM.

        Args:
            messages: List of conversation messages
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens in response
            **kwargs: Provider-specific options

        Returns:
            LLMResponse with generated content
        """
        pass

    @abstractmethod
    async def complete_stream(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs,
    ) -> AsyncIterator[str]:
        """
        Generate a streaming completion from the LLM.

        Yields:
            Chunks of generated text
        """
        pass


class LiteLLMProvider(LLMProvider):
    """
    LLM Provider using LiteLLM for unified API access.
    Supports 100+ LLM providers through a single interface.
    """

    # Model mapping for different providers
    MODEL_MAP = {
        "openai": {
            "default": "gpt-4o-mini",
            "models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
        },
        "anthropic": {
            "default": "claude-3-haiku-20240307",
            "models": ["claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"],
        },
        "sarvam": {
            "default": "sarvam/sarvam-2b-v0.5",
            "models": ["sarvam/sarvam-2b-v0.5"],
        },
        "azure": {
            "default": "azure/gpt-4o-mini",
            "models": ["azure/gpt-4o", "azure/gpt-4o-mini"],
        },
        "cohere": {
            "default": "command-r",
            "models": ["command-r", "command-r-plus"],
        },
        "mistral": {
            "default": "mistral/mistral-small-latest",
            "models": ["mistral/mistral-large-latest", "mistral/mistral-small-latest"],
        },
    }

    def __init__(
        self,
        provider: str | None = None,
        model: str | None = None,
        api_key: str | None = None,
    ):
        self._provider = provider or settings.llm_provider
        self._model = model or settings.llm_model
        self._api_key = api_key or settings.llm_api_key

        # Configure LiteLLM
        self._configure_litellm()

    def _configure_litellm(self) -> None:
        """Configure LiteLLM with API keys and settings."""
        # Set API key based on provider
        if self._provider == "openai":
            litellm.openai_key = self._api_key
        elif self._provider == "anthropic":
            litellm.anthropic_key = self._api_key
        elif self._provider == "sarvam":
            # Sarvam uses OpenAI-compatible API
            litellm.api_base = settings.sarvam_api_url
            litellm.api_key = settings.sarvam_api_key
        elif self._provider == "cohere":
            litellm.cohere_key = self._api_key
        elif self._provider == "mistral":
            litellm.api_key = self._api_key

        # Enable caching for repeated queries (optional)
        litellm.cache = None  # Can enable Redis cache here

        # Set callbacks for logging (optional)
        litellm.success_callback = []
        litellm.failure_callback = []

    @property
    def provider_name(self) -> str:
        return self._provider

    @property
    def model_name(self) -> str:
        """Get the full model name for LiteLLM."""
        # If model already has provider prefix, use as-is
        if "/" in self._model:
            return self._model

        # Get default model for provider
        provider_config = self.MODEL_MAP.get(self._provider, {})
        if self._model in provider_config.get("models", []):
            if self._provider in ["azure", "sarvam", "mistral"]:
                return f"{self._provider}/{self._model}"
            return self._model

        return provider_config.get("default", self._model)

    async def complete(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs,
    ) -> LLMResponse:
        """Generate completion using LiteLLM."""
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        logger.info(
            "llm_completion_request",
            provider=self._provider,
            model=self.model_name,
            message_count=len(messages),
        )

        try:
            response = await acompletion(
                model=self.model_name,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs,
            )

            content = response.choices[0].message.content
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            } if response.usage else None

            logger.info(
                "llm_completion_success",
                provider=self._provider,
                model=self.model_name,
                tokens=usage.get("total_tokens") if usage else None,
            )

            return LLMResponse(
                content=content,
                model=self.model_name,
                usage=usage,
                raw_response=response,
            )

        except Exception as e:
            logger.error(
                "llm_completion_error",
                provider=self._provider,
                model=self.model_name,
                error=str(e),
            )
            raise

    async def complete_stream(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs,
    ) -> AsyncIterator[str]:
        """Generate streaming completion using LiteLLM."""
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        logger.info(
            "llm_stream_request",
            provider=self._provider,
            model=self.model_name,
        )

        try:
            response = await acompletion(
                model=self.model_name,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
                **kwargs,
            )

            async for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(
                "llm_stream_error",
                provider=self._provider,
                error=str(e),
            )
            raise


class LLMService:
    """
    High-level LLM service for the Voice Crop Readiness system.
    Provides application-specific LLM functionality.
    """

    def __init__(self, provider: LLMProvider | None = None):
        self.provider = provider or LiteLLMProvider()

    async def extract_intent(
        self,
        user_input: str,
        language: str,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Extract intent and entities from user input.
        Used for understanding farmer responses.
        """
        system_prompt = """You are a helpful assistant that extracts intent and entities from farmer responses.
        Return JSON with: {"intent": "...", "entities": {...}, "confidence": 0.0-1.0}
        Focus on agricultural context: crops, seeds, fertilizers, irrigation, concerns."""

        user_prompt = f"Language: {language}\nInput: {user_input}"
        if context:
            user_prompt += f"\nContext: {context}"

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=user_prompt),
        ]

        response = await self.provider.complete(
            messages=messages,
            temperature=0.3,
            max_tokens=200,
        )

        # Parse JSON response
        import json
        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {
                "intent": "unknown",
                "entities": {},
                "confidence": 0.5,
                "raw": response.content,
            }

    async def generate_clarification(
        self,
        question: str,
        language: str,
        previous_response: str | None = None,
    ) -> str:
        """
        Generate a clarification prompt for unclear responses.
        """
        system_prompt = f"""You are a helpful voice assistant speaking to farmers in {language}.
        Generate a short, simple clarification question (max 20 words).
        Use simple vocabulary appropriate for farmers with limited literacy.
        Be respectful and patient."""

        user_prompt = f"Original question: {question}"
        if previous_response:
            user_prompt += f"\nUnclear response: {previous_response}"
        user_prompt += "\nGenerate a clarification in the same language."

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=user_prompt),
        ]

        response = await self.provider.complete(
            messages=messages,
            temperature=0.5,
            max_tokens=100,
        )

        return response.content

    async def translate_text(
        self,
        text: str,
        source_language: str,
        target_language: str,
    ) -> str:
        """
        Translate text between languages.
        Useful for advisory content translation.
        """
        system_prompt = """You are a translator specializing in agricultural terminology.
        Translate accurately while keeping language simple and farmer-friendly."""

        user_prompt = f"Translate from {source_language} to {target_language}:\n{text}"

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=user_prompt),
        ]

        response = await self.provider.complete(
            messages=messages,
            temperature=0.3,
            max_tokens=500,
        )

        return response.content


# Singleton instance
_llm_service: LLMService | None = None


def get_llm_service() -> LLMService:
    """Get the LLM service singleton."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
