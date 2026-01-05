"""
Agent State Machine Implementation
Based on agent_state_machine.md specification.

The agent acts as a state machine with clear transitions, retries, and exit conditions.
State flow: INIT → LANGUAGE_SELECTION → CONSENT → FARMER_PROFILE → CROP_READINESS → ADVISORY → FOLLOW_UP_OFFER → END
"""

from abc import ABC, abstractmethod
from typing import Any

from app.core.logging import get_logger
from app.models import (
    AgentState,
    AgentPrompt,
    AgentResponse,
    ConversationState,
    Language,
    InputType,
)
from app.services.agent.prompts import PromptManager

logger = get_logger(__name__)


# Maximum retries before skipping a question
MAX_RETRIES = 2


class StateHandler(ABC):
    """Abstract base class for state handlers."""

    def __init__(self, prompt_manager: PromptManager):
        self.prompt_manager = prompt_manager

    @abstractmethod
    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Handle entry into this state - generate initial prompt."""
        pass

    @abstractmethod
    async def handle_input(
        self,
        state: ConversationState,
        input_text: str,
        confidence: float,
    ) -> tuple[AgentState, Any]:
        """
        Handle user input in this state.
        Returns: (next_state, extracted_value)
        """
        pass

    def get_retry_prompt(self, state: ConversationState) -> AgentPrompt:
        """Get retry prompt for low confidence or invalid input."""
        return self.prompt_manager.get_retry_prompt(
            state.current_state,
            state.language or Language.HINDI,
        )


class InitHandler(StateHandler):
    """Handler for INIT state."""

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Initialize call and immediately transition to LANGUAGE_SELECTION."""
        logger.info("call_initialized", call_id=state.call_id)
        state.transition_to(AgentState.LANGUAGE_SELECTION)

        prompt = self.prompt_manager.get_language_selection_prompt()
        return AgentResponse(
            agent_state=AgentState.LANGUAGE_SELECTION,
            prompt=prompt,
            next_expected_input=InputType.DTMF,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        # INIT state doesn't process input
        return AgentState.LANGUAGE_SELECTION, None


class LanguageSelectionHandler(StateHandler):
    """Handler for LANGUAGE_SELECTION state."""

    DTMF_LANGUAGE_MAP = {
        "1": Language.KANNADA,
        "2": Language.HINDI,
        "3": Language.MARATHI,
        "4": Language.TELUGU,
        "5": Language.TAMIL,
        "6": Language.ENGLISH,
    }

    SPEECH_LANGUAGE_MAP = {
        # Kannada
        "kannada": Language.KANNADA,
        "ಕನ್ನಡ": Language.KANNADA,
        # Hindi
        "hindi": Language.HINDI,
        "हिंदी": Language.HINDI,
        # Marathi
        "marathi": Language.MARATHI,
        "मराठी": Language.MARATHI,
        # Telugu
        "telugu": Language.TELUGU,
        "తెలుగు": Language.TELUGU,
        # Tamil
        "tamil": Language.TAMIL,
        "தமிழ்": Language.TAMIL,
        # English
        "english": Language.ENGLISH,
    }

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Prompt for language selection."""
        prompt = self.prompt_manager.get_language_selection_prompt()
        return AgentResponse(
            agent_state=AgentState.LANGUAGE_SELECTION,
            prompt=prompt,
            next_expected_input=InputType.DTMF,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        """Parse language from DTMF or speech input."""
        input_lower = input_text.lower().strip()

        # Try DTMF first
        if input_lower in self.DTMF_LANGUAGE_MAP:
            language = self.DTMF_LANGUAGE_MAP[input_lower]
            logger.info("language_selected", call_id=state.call_id, language=language.value)
            return AgentState.CONSENT, language

        # Try speech recognition
        for key, lang in self.SPEECH_LANGUAGE_MAP.items():
            if key in input_lower:
                logger.info("language_selected", call_id=state.call_id, language=lang.value)
                return AgentState.CONSENT, lang

        # If retries exhausted, default to Hindi
        if state.retry_count >= MAX_RETRIES:
            logger.warning(
                "language_defaulted",
                call_id=state.call_id,
                default=Language.HINDI.value,
            )
            return AgentState.CONSENT, Language.HINDI

        return AgentState.LANGUAGE_SELECTION, None


class ConsentHandler(StateHandler):
    """Handler for CONSENT state - MANDATORY."""

    CONSENT_POSITIVE = {"yes", "haan", "ha", "ho", "okay", "ok", "1", "ಹೌದು", "हाँ", "అవును", "ஆம்"}
    CONSENT_NEGATIVE = {"no", "nahi", "nahin", "2", "ಇಲ್ಲ", "नहीं", "కాదు", "இல்லை"}

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Prompt for consent."""
        prompt = self.prompt_manager.get_consent_prompt(state.language or Language.HINDI)
        return AgentResponse(
            agent_state=AgentState.CONSENT,
            prompt=prompt,
            next_expected_input=InputType.SPEECH,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        """Parse consent from user input."""
        input_lower = input_text.lower().strip()

        # Check for positive consent
        if any(word in input_lower for word in self.CONSENT_POSITIVE):
            logger.info("consent_given", call_id=state.call_id)
            return AgentState.FARMER_PROFILE, True

        # Check for negative consent
        if any(word in input_lower for word in self.CONSENT_NEGATIVE):
            logger.info("consent_denied", call_id=state.call_id)
            return AgentState.END, False

        # If retries exhausted, treat as consent denied (safer default)
        if state.retry_count >= MAX_RETRIES:
            logger.warning("consent_unclear_ending", call_id=state.call_id)
            return AgentState.END, False

        return AgentState.CONSENT, None


class FarmerProfileHandler(StateHandler):
    """Handler for FARMER_PROFILE state - lightweight profiling."""

    PROFILE_QUESTIONS = ["district", "landholding", "irrigation_type"]

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Prompt for next profile question or skip to crop readiness."""
        # Determine which question to ask
        current_q = state.current_question_key

        if current_q is None or current_q not in self.PROFILE_QUESTIONS:
            state.current_question_key = "district"

        prompt = self.prompt_manager.get_profile_question_prompt(
            state.current_question_key or "district",
            state.language or Language.HINDI,
        )
        return AgentResponse(
            agent_state=AgentState.FARMER_PROFILE,
            prompt=prompt,
            next_expected_input=InputType.SPEECH,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        """Parse profile response and move to next question or state."""
        current_q = state.current_question_key or "district"
        current_idx = self.PROFILE_QUESTIONS.index(current_q) if current_q in self.PROFILE_QUESTIONS else 0

        # Store answer if confidence is acceptable
        if confidence >= 0.6 or state.retry_count >= MAX_RETRIES:
            # Move to next question or next state
            if current_idx + 1 < len(self.PROFILE_QUESTIONS):
                next_q = self.PROFILE_QUESTIONS[current_idx + 1]
                return AgentState.FARMER_PROFILE, {"question": current_q, "answer": input_text, "next_question": next_q}
            else:
                return AgentState.CROP_READINESS, {"question": current_q, "answer": input_text}

        # Low confidence - retry
        return AgentState.FARMER_PROFILE, None


class CropReadinessHandler(StateHandler):
    """Handler for CROP_READINESS state - core data capture."""

    # Mandatory questions as per requirements
    READINESS_QUESTIONS = [
        "crop_planned",
        "seed_available",
        "fertilizer_available",
        "irrigation_adequate",
        "primary_concern",
    ]

    YES_WORDS = {"yes", "haan", "ha", "ho", "1", "ಹೌದು", "हाँ", "అవును", "ஆம்", "available", "है"}
    NO_WORDS = {"no", "nahi", "nahin", "2", "ಇಲ್ಲ", "नहीं", "కాదు", "இல்லை", "not", "नहीं"}

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Prompt for next readiness question."""
        # Find first unanswered question
        for q in self.READINESS_QUESTIONS:
            if q not in state.collected_answers:
                state.current_question_key = q
                break
        else:
            # All questions answered, move to advisory
            return AgentResponse(
                agent_state=AgentState.ADVISORY,
                prompt=AgentPrompt(text="", language=state.language.value if state.language else "hi"),
                should_end_call=False,
            )

        prompt = self.prompt_manager.get_readiness_question_prompt(
            state.current_question_key,
            state.language or Language.HINDI,
        )
        return AgentResponse(
            agent_state=AgentState.CROP_READINESS,
            prompt=prompt,
            next_expected_input=InputType.SPEECH,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        """Parse readiness response."""
        current_q = state.current_question_key
        input_lower = input_text.lower().strip()

        # Parse boolean questions
        if current_q in ["seed_available", "fertilizer_available", "irrigation_adequate"]:
            if any(word in input_lower for word in self.YES_WORDS):
                answer = True
            elif any(word in input_lower for word in self.NO_WORDS):
                answer = False
            elif state.retry_count >= MAX_RETRIES:
                answer = None  # Unknown
            else:
                return AgentState.CROP_READINESS, None  # Retry
        else:
            # Free-form answers (crop_planned, primary_concern)
            if confidence >= 0.5 or state.retry_count >= MAX_RETRIES:
                answer = input_text
            else:
                return AgentState.CROP_READINESS, None  # Retry

        # Check if all READINESS questions answered (not profile questions)
        answered_readiness = sum(1 for q in self.READINESS_QUESTIONS if q in state.collected_answers) + 1
        if answered_readiness >= len(self.READINESS_QUESTIONS):
            return AgentState.ADVISORY, {"question": current_q, "answer": answer}
        else:
            return AgentState.CROP_READINESS, {"question": current_q, "answer": answer}


class AdvisoryHandler(StateHandler):
    """Handler for ADVISORY state."""

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Generate and deliver advisory."""
        # Advisory selection happens in the service layer
        prompt = self.prompt_manager.get_advisory_intro_prompt(state.language or Language.HINDI)
        return AgentResponse(
            agent_state=AgentState.ADVISORY,
            prompt=prompt,
            next_expected_input=InputType.SPEECH,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        """After advisory, move to follow-up offer."""
        return AgentState.FOLLOW_UP_OFFER, None


class FollowUpOfferHandler(StateHandler):
    """Handler for FOLLOW_UP_OFFER state."""

    POSITIVE_WORDS = {"yes", "haan", "ha", "ho", "1", "whatsapp", "telegram", "ಹೌದು", "हाँ"}

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Offer WhatsApp/Telegram follow-up."""
        prompt = self.prompt_manager.get_follow_up_prompt(state.language or Language.HINDI)
        return AgentResponse(
            agent_state=AgentState.FOLLOW_UP_OFFER,
            prompt=prompt,
            next_expected_input=InputType.SPEECH,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        """Parse follow-up preference."""
        input_lower = input_text.lower().strip()

        opted_in = any(word in input_lower for word in self.POSITIVE_WORDS)
        return AgentState.END, {"follow_up_opted": opted_in}


class EndHandler(StateHandler):
    """Handler for END state."""

    async def handle_entry(self, state: ConversationState) -> AgentResponse:
        """Thank user and end call."""
        prompt = self.prompt_manager.get_end_prompt(state.language or Language.HINDI)
        return AgentResponse(
            agent_state=AgentState.END,
            prompt=prompt,
            should_end_call=True,
        )

    async def handle_input(
        self, state: ConversationState, input_text: str, confidence: float
    ) -> tuple[AgentState, Any]:
        """END state doesn't process input."""
        return AgentState.END, None


class AgentStateMachine:
    """
    Main state machine orchestrator.
    Manages state transitions and delegates to appropriate handlers.
    """

    def __init__(self, prompt_manager: PromptManager | None = None):
        self.prompt_manager = prompt_manager or PromptManager()
        self.handlers: dict[AgentState, StateHandler] = {
            AgentState.INIT: InitHandler(self.prompt_manager),
            AgentState.LANGUAGE_SELECTION: LanguageSelectionHandler(self.prompt_manager),
            AgentState.CONSENT: ConsentHandler(self.prompt_manager),
            AgentState.FARMER_PROFILE: FarmerProfileHandler(self.prompt_manager),
            AgentState.CROP_READINESS: CropReadinessHandler(self.prompt_manager),
            AgentState.ADVISORY: AdvisoryHandler(self.prompt_manager),
            AgentState.FOLLOW_UP_OFFER: FollowUpOfferHandler(self.prompt_manager),
            AgentState.END: EndHandler(self.prompt_manager),
        }

    async def start(self, state: ConversationState) -> AgentResponse:
        """Start a new conversation."""
        logger.info("state_machine_start", call_id=state.call_id)
        handler = self.handlers[AgentState.INIT]
        return await handler.handle_entry(state)

    async def process_input(
        self,
        state: ConversationState,
        input_text: str,
        confidence: float = 1.0,
    ) -> AgentResponse:
        """
        Process user input and return next response.

        Args:
            state: Current conversation state
            input_text: User input (transcribed speech or DTMF)
            confidence: ASR confidence score (1.0 for DTMF)

        Returns:
            AgentResponse with next prompt and state
        """
        current_handler = self.handlers[state.current_state]

        logger.info(
            "processing_input",
            call_id=state.call_id,
            current_state=state.current_state.value,
            input_preview=input_text[:50] if input_text else "",
            confidence=confidence,
        )

        # Process input and get next state
        next_state, extracted_value = await current_handler.handle_input(
            state, input_text, confidence
        )

        # Handle state transition
        if next_state != state.current_state or extracted_value is not None:
            # Valid transition
            self._apply_state_changes(state, next_state, extracted_value)
            state.reset_retry()

            # Get entry prompt for new state
            next_handler = self.handlers[next_state]
            response = await next_handler.handle_entry(state)

            logger.info(
                "state_transition",
                call_id=state.call_id,
                from_state=state.current_state.value,
                to_state=next_state.value,
            )
            return response
        else:
            # Need retry
            state.increment_retry()
            retry_prompt = current_handler.get_retry_prompt(state)

            logger.info(
                "retry_requested",
                call_id=state.call_id,
                state=state.current_state.value,
                retry_count=state.retry_count,
            )

            return AgentResponse(
                agent_state=state.current_state,
                prompt=retry_prompt,
            )

    def _apply_state_changes(
        self,
        state: ConversationState,
        next_state: AgentState,
        extracted_value: Any,
    ) -> None:
        """Apply changes to conversation state based on extracted value."""
        current = state.current_state

        if current == AgentState.LANGUAGE_SELECTION and isinstance(extracted_value, Language):
            state.language = extracted_value

        elif current == AgentState.CONSENT and isinstance(extracted_value, bool):
            state.consent_status = extracted_value

        elif current in [AgentState.FARMER_PROFILE, AgentState.CROP_READINESS]:
            if isinstance(extracted_value, dict):
                question = extracted_value.get("question")
                answer = extracted_value.get("answer")
                if question and answer is not None:
                    state.set_answer(question, answer)
                # Handle next question pointer for profile
                if "next_question" in extracted_value:
                    state.current_question_key = extracted_value["next_question"]

        elif current == AgentState.FOLLOW_UP_OFFER:
            if isinstance(extracted_value, dict):
                state.set_answer("follow_up_opted", extracted_value.get("follow_up_opted", False))

        state.transition_to(next_state)
