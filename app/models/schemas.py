"""
Core domain models for the Voice Crop Readiness System.
Based on data_models.md specification.
"""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


# ============================================================================
# Enums
# ============================================================================


class AgentState(str, Enum):
    """Agent state machine states as defined in agent_state_machine.md."""

    INIT = "INIT"
    LANGUAGE_SELECTION = "LANGUAGE_SELECTION"
    CONSENT = "CONSENT"
    FARMER_PROFILE = "FARMER_PROFILE"
    CROP_READINESS = "CROP_READINESS"
    ADVISORY = "ADVISORY"
    FOLLOW_UP_OFFER = "FOLLOW_UP_OFFER"
    END = "END"


class Language(str, Enum):
    """Supported Indian languages."""

    KANNADA = "kn"
    HINDI = "hi"
    MARATHI = "mr"
    TELUGU = "te"
    TAMIL = "ta"
    ENGLISH = "en"


class CompletionStatus(str, Enum):
    """Call completion status."""

    COMPLETED = "completed"
    DROPPED = "dropped"
    CONSENT_DENIED = "consent_denied"
    TIMEOUT = "timeout"
    ERROR = "error"


class CallDirection(str, Enum):
    """Call direction."""

    INBOUND = "inbound"
    OUTBOUND = "outbound"


class IrrigationType(str, Enum):
    """Irrigation types."""

    RAINFED = "rainfed"
    BOREWELL = "borewell"
    CANAL = "canal"
    DRIP = "drip"
    OTHER = "other"


class LandholdingCategory(str, Enum):
    """Landholding categories."""

    MARGINAL = "marginal"  # < 1 hectare
    SMALL = "small"  # 1-2 hectares
    OTHER = "other"  # > 2 hectares


class InputType(str, Enum):
    """Input type for agent interaction."""

    SPEECH = "speech"
    DTMF = "dtmf"


class ChannelType(str, Enum):
    """Messaging channel types."""

    WHATSAPP = "whatsapp"
    TELEGRAM = "telegram"


class AdvisoryCategory(str, Enum):
    """Advisory categories."""

    SEED_AVAILABILITY = "seed_availability"
    FERTILIZER_AVAILABILITY = "fertilizer_availability"
    WATER_MANAGEMENT = "water_management"
    GENERAL = "general"


# ============================================================================
# API Request/Response Models
# ============================================================================


class StartCallRequest(BaseModel):
    """Request to start a new call session."""

    call_id: str = Field(..., description="Unique call identifier")
    phone_hash: str = Field(..., description="SHA256 hashed phone number")
    direction: CallDirection = Field(default=CallDirection.INBOUND)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentPrompt(BaseModel):
    """Prompt to be delivered to the user."""

    text: str = Field(..., description="Text to be spoken")
    language: str = Field(..., description="Language code")
    audio_url: str | None = Field(default=None, description="Pre-generated audio URL")


class StartCallResponse(BaseModel):
    """Response after starting a call session."""

    agent_state: AgentState
    prompt: AgentPrompt


class AgentInputRequest(BaseModel):
    """Speech input from the user."""

    call_id: str
    input_type: InputType = InputType.SPEECH
    text: str = Field(..., description="Transcribed text from ASR")
    confidence: float = Field(..., ge=0.0, le=1.0, description="ASR confidence score")


class DTMFInputRequest(BaseModel):
    """DTMF input from the user."""

    call_id: str
    digit: str = Field(..., pattern=r"^[0-9*#]$", description="DTMF digit pressed")


class AgentResponse(BaseModel):
    """Agent response after processing input."""

    agent_state: AgentState
    prompt: AgentPrompt
    should_end_call: bool = False
    next_expected_input: InputType = InputType.SPEECH


class GenerateAdvisoryRequest(BaseModel):
    """Request to generate advisory."""

    language: Language
    context: dict[str, Any] = Field(..., description="Collected farmer context")


class AdvisoryResponse(BaseModel):
    """Generated advisory response."""

    advisory_id: str
    text: str
    audio_url: str | None = None
    duration_sec: int


class ChannelNotifyRequest(BaseModel):
    """Request to send notification via channel."""

    call_id: str
    channel: ChannelType
    language: Language
    payload: dict[str, Any]


class EndCallRequest(BaseModel):
    """Request to end a call session."""

    call_id: str
    duration: int = Field(..., ge=0, description="Call duration in seconds")
    completion_status: CompletionStatus


# ============================================================================
# Domain Models (for persistence)
# ============================================================================


class CallSession(BaseModel):
    """Call session data model - stored in database."""

    call_id: str
    phone_hash: str
    direction: CallDirection = CallDirection.INBOUND
    language: Language | None = None
    consent: bool = False
    start_time: datetime
    end_time: datetime | None = None
    duration_sec: int | None = None
    completion_status: CompletionStatus | None = None

    class Config:
        from_attributes = True


class FarmerProfile(BaseModel):
    """Lightweight farmer profile - no PII stored."""

    district: str | None = None
    landholding_category: LandholdingCategory | None = None
    irrigation_type: IrrigationType | None = None


class FarmerResponse(BaseModel):
    """Individual response to a question."""

    call_id: str
    question_key: str
    answer: Any
    confidence: float = Field(ge=0.0, le=1.0)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Advisory(BaseModel):
    """Advisory content model."""

    advisory_id: str
    language: Language
    category: AdvisoryCategory
    text: str
    audio_url: str | None = None
    duration_sec: int


class ConsentLog(BaseModel):
    """Consent audit log."""

    call_id: str
    consent: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AdvisoryDelivery(BaseModel):
    """Record of advisory delivery."""

    call_id: str
    advisory_id: str
    delivery_channel: str  # "call", "whatsapp", "telegram"
    delivered_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# Conversation State (stored in Redis)
# ============================================================================


class ConversationState(BaseModel):
    """
    Ephemeral conversation state stored in Redis.
    As defined in agent_state_machine.md.
    """

    call_id: str
    language: Language | None = None
    consent_status: bool = False
    current_state: AgentState = AgentState.INIT
    farmer_profile: FarmerProfile = Field(default_factory=FarmerProfile)
    collected_answers: dict[str, Any] = Field(default_factory=dict)
    retry_count: int = 0
    current_question_key: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def increment_retry(self) -> None:
        """Increment retry count."""
        self.retry_count += 1
        self.updated_at = datetime.utcnow()

    def reset_retry(self) -> None:
        """Reset retry count."""
        self.retry_count = 0
        self.updated_at = datetime.utcnow()

    def set_answer(self, key: str, value: Any) -> None:
        """Set an answer in collected answers."""
        self.collected_answers[key] = value
        self.updated_at = datetime.utcnow()

    def transition_to(self, new_state: AgentState) -> None:
        """Transition to a new state."""
        self.current_state = new_state
        self.retry_count = 0
        self.updated_at = datetime.utcnow()
