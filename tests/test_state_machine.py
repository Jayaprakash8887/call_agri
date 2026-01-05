"""
Tests for the Agent State Machine.
"""

import pytest
from app.models import (
    AgentState,
    ConversationState,
    Language,
)
from app.services.agent import AgentStateMachine


@pytest.fixture
def state_machine():
    """Create a state machine instance for testing."""
    return AgentStateMachine()


@pytest.fixture
def conversation_state():
    """Create a conversation state for testing."""
    return ConversationState(call_id="test-call-001")


class TestAgentStateMachine:
    """Test suite for AgentStateMachine."""

    @pytest.mark.asyncio
    async def test_start_initializes_state(self, state_machine, conversation_state):
        """Test that start() initializes the conversation correctly."""
        response = await state_machine.start(conversation_state)

        assert response.agent_state == AgentState.LANGUAGE_SELECTION
        assert conversation_state.current_state == AgentState.LANGUAGE_SELECTION
        assert "1" in response.prompt.text  # Language selection prompt

    @pytest.mark.asyncio
    async def test_language_selection_dtmf(self, state_machine, conversation_state):
        """Test language selection via DTMF."""
        await state_machine.start(conversation_state)

        # Select Kannada (1)
        response = await state_machine.process_input(
            state=conversation_state,
            input_text="1",
            confidence=1.0,
        )

        assert conversation_state.language == Language.KANNADA
        assert response.agent_state == AgentState.CONSENT

    @pytest.mark.asyncio
    async def test_language_selection_speech(self, state_machine, conversation_state):
        """Test language selection via speech."""
        await state_machine.start(conversation_state)

        # Select Hindi via speech
        response = await state_machine.process_input(
            state=conversation_state,
            input_text="hindi",
            confidence=0.9,
        )

        assert conversation_state.language == Language.HINDI
        assert response.agent_state == AgentState.CONSENT

    @pytest.mark.asyncio
    async def test_consent_accepted(self, state_machine, conversation_state):
        """Test consent acceptance flow."""
        await state_machine.start(conversation_state)

        # Select language
        await state_machine.process_input(conversation_state, "2", 1.0)

        # Accept consent
        response = await state_machine.process_input(
            state=conversation_state,
            input_text="haan",
            confidence=0.95,
        )

        assert conversation_state.consent_status is True
        assert response.agent_state == AgentState.FARMER_PROFILE

    @pytest.mark.asyncio
    async def test_consent_denied(self, state_machine, conversation_state):
        """Test consent denial leads to END state."""
        await state_machine.start(conversation_state)

        # Select language
        await state_machine.process_input(conversation_state, "2", 1.0)

        # Deny consent
        response = await state_machine.process_input(
            state=conversation_state,
            input_text="nahi",
            confidence=0.95,
        )

        assert conversation_state.consent_status is False
        assert response.agent_state == AgentState.END
        assert response.should_end_call is True

    @pytest.mark.asyncio
    async def test_retry_on_low_confidence(self, state_machine, conversation_state):
        """Test retry mechanism on low confidence input."""
        await state_machine.start(conversation_state)

        # Low confidence input
        response = await state_machine.process_input(
            state=conversation_state,
            input_text="unclear",
            confidence=0.3,
        )

        # Should stay in same state and increment retry
        assert conversation_state.current_state == AgentState.LANGUAGE_SELECTION
        assert conversation_state.retry_count == 1

    @pytest.mark.asyncio
    async def test_skip_after_max_retries(self, state_machine, conversation_state):
        """Test that question is skipped after max retries."""
        await state_machine.start(conversation_state)

        # First retry
        await state_machine.process_input(conversation_state, "unclear", 0.3)
        assert conversation_state.retry_count == 1

        # Second retry
        await state_machine.process_input(conversation_state, "unclear", 0.3)
        assert conversation_state.retry_count == 2

        # Third attempt - should default and move on
        response = await state_machine.process_input(
            state=conversation_state,
            input_text="unclear",
            confidence=0.3,
        )

        # Should have defaulted to Hindi and moved to CONSENT
        assert conversation_state.language == Language.HINDI
        assert response.agent_state == AgentState.CONSENT

    @pytest.mark.asyncio
    async def test_full_happy_path(self, state_machine, conversation_state):
        """Test complete happy path through all states."""
        # Start
        await state_machine.start(conversation_state)
        assert conversation_state.current_state == AgentState.LANGUAGE_SELECTION

        # Language selection
        await state_machine.process_input(conversation_state, "2", 1.0)
        assert conversation_state.current_state == AgentState.CONSENT

        # Consent
        await state_machine.process_input(conversation_state, "yes", 0.95)
        assert conversation_state.current_state == AgentState.FARMER_PROFILE

        # Profile questions (3: district, landholding, irrigation_type)
        await state_machine.process_input(conversation_state, "Bangalore", 0.9)
        await state_machine.process_input(conversation_state, "one acre", 0.85)
        await state_machine.process_input(conversation_state, "borewell", 0.9)
        assert conversation_state.current_state == AgentState.CROP_READINESS

        # Crop readiness questions - answer each one and check state
        # Question 1: crop_planned
        await state_machine.process_input(conversation_state, "paddy", 0.9)
        # Question 2: seed_available
        await state_machine.process_input(conversation_state, "yes", 0.95)
        # Question 3: fertilizer_available
        await state_machine.process_input(conversation_state, "yes", 0.9)
        # Question 4: irrigation_adequate
        await state_machine.process_input(conversation_state, "yes", 0.9)
        # Question 5: primary_concern - should transition to ADVISORY after this
        await state_machine.process_input(conversation_state, "water concern", 0.8)

        # After all readiness questions, should be in ADVISORY
        assert conversation_state.current_state == AgentState.ADVISORY, \
            f"Expected ADVISORY but got {conversation_state.current_state}, answers: {conversation_state.collected_answers}"

        # Advisory acknowledgment
        await state_machine.process_input(conversation_state, "okay", 0.9)
        assert conversation_state.current_state == AgentState.FOLLOW_UP_OFFER

        # Follow-up offer
        response = await state_machine.process_input(conversation_state, "yes", 0.9)
        assert conversation_state.current_state == AgentState.END
        assert response.should_end_call is True


class TestLanguageMapping:
    """Test language selection mappings."""

    @pytest.mark.asyncio
    async def test_all_dtmf_languages(self, state_machine):
        """Test all DTMF language mappings."""
        dtmf_map = {
            "1": Language.KANNADA,
            "2": Language.HINDI,
            "3": Language.MARATHI,
            "4": Language.TELUGU,
            "5": Language.TAMIL,
            "6": Language.ENGLISH,
        }

        for digit, expected_lang in dtmf_map.items():
            state = ConversationState(call_id=f"test-{digit}")
            await state_machine.start(state)
            await state_machine.process_input(state, digit, 1.0)

            assert state.language == expected_lang, f"DTMF {digit} should map to {expected_lang}"


class TestConsentHandling:
    """Test consent handling scenarios."""

    @pytest.mark.asyncio
    async def test_consent_positive_variations(self, state_machine):
        """Test various positive consent phrases."""
        positive_phrases = ["yes", "haan", "ha", "okay", "1"]

        for phrase in positive_phrases:
            state = ConversationState(call_id=f"test-consent-{phrase}")
            await state_machine.start(state)
            await state_machine.process_input(state, "2", 1.0)  # Select Hindi
            await state_machine.process_input(state, phrase, 0.95)

            assert state.consent_status is True, f"'{phrase}' should be accepted as consent"

    @pytest.mark.asyncio
    async def test_consent_negative_variations(self, state_machine):
        """Test various negative consent phrases."""
        negative_phrases = ["no", "nahi", "nahin", "2"]

        for phrase in negative_phrases:
            state = ConversationState(call_id=f"test-no-consent-{phrase}")
            await state_machine.start(state)
            await state_machine.process_input(state, "2", 1.0)  # Select Hindi
            response = await state_machine.process_input(state, phrase, 0.95)

            assert state.consent_status is False, f"'{phrase}' should deny consent"
            assert response.should_end_call is True
