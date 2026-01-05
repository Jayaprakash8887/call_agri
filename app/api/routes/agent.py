"""
Agent interaction endpoints.
Handles user input processing and state transitions.
"""

from fastapi import APIRouter, HTTPException, status

from app.core.logging import get_logger
from app.db import get_state_store, ConsentLogRepository
from app.models import (
    AgentInputRequest,
    DTMFInputRequest,
    AgentResponse,
    ConversationState,
    ConsentLog,
    AgentState,
)
from app.services.agent import AgentStateMachine

logger = get_logger(__name__)
router = APIRouter()


@router.post("/input", response_model=AgentResponse)
async def process_speech_input(request: AgentInputRequest):
    """
    Process speech input from ASR.

    This is called when ASR transcribes user speech.
    Updates conversation state and returns next prompt.
    """
    logger.info(
        "speech_input_received",
        call_id=request.call_id,
        text_preview=request.text[:50] if request.text else "",
        confidence=request.confidence,
    )

    state_store = get_state_store()

    # Get conversation state
    state_data = await state_store.get(request.call_id)

    if not state_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active call found: {request.call_id}",
        )

    # Reconstruct conversation state
    conversation_state = ConversationState(**state_data)
    previous_state = conversation_state.current_state

    # Process input through state machine
    state_machine = AgentStateMachine()
    response = await state_machine.process_input(
        state=conversation_state,
        input_text=request.text,
        confidence=request.confidence,
    )

    # Log consent if captured
    if previous_state == AgentState.CONSENT and conversation_state.consent_status:
        await ConsentLogRepository.create(
            ConsentLog(
                call_id=request.call_id,
                consent=conversation_state.consent_status,
            )
        )

    # Save updated state
    await state_store.set(request.call_id, conversation_state.model_dump())

    logger.info(
        "speech_input_processed",
        call_id=request.call_id,
        new_state=response.agent_state.value,
    )

    return response


@router.post("/dtmf", response_model=AgentResponse)
async def process_dtmf_input(request: DTMFInputRequest):
    """
    Process DTMF digit input.

    This is called when user presses a phone key.
    DTMF has confidence 1.0 (always accurate).
    """
    logger.info(
        "dtmf_input_received",
        call_id=request.call_id,
        digit=request.digit,
    )

    state_store = get_state_store()

    # Get conversation state
    state_data = await state_store.get(request.call_id)

    if not state_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active call found: {request.call_id}",
        )

    # Reconstruct conversation state
    conversation_state = ConversationState(**state_data)
    previous_state = conversation_state.current_state

    # Process DTMF as high-confidence input
    state_machine = AgentStateMachine()
    response = await state_machine.process_input(
        state=conversation_state,
        input_text=request.digit,
        confidence=1.0,  # DTMF is always accurate
    )

    # Log consent if captured
    if previous_state == AgentState.CONSENT and conversation_state.consent_status:
        await ConsentLogRepository.create(
            ConsentLog(
                call_id=request.call_id,
                consent=conversation_state.consent_status,
            )
        )

    # Save updated state
    await state_store.set(request.call_id, conversation_state.model_dump())

    logger.info(
        "dtmf_input_processed",
        call_id=request.call_id,
        new_state=response.agent_state.value,
    )

    return response


@router.get("/state/{call_id}")
async def get_agent_state(call_id: str):
    """
    Get the current agent state for a call.

    Useful for debugging and monitoring.
    """
    state_store = get_state_store()
    state_data = await state_store.get(call_id)

    if not state_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active call found: {call_id}",
        )

    return {
        "call_id": call_id,
        "state": state_data,
    }


@router.post("/silence/{call_id}", response_model=AgentResponse)
async def handle_silence(call_id: str):
    """
    Handle silence timeout.

    Called when user doesn't respond within silence timeout.
    Triggers retry or skip based on retry count.
    """
    logger.info("silence_timeout", call_id=call_id)

    state_store = get_state_store()
    state_data = await state_store.get(call_id)

    if not state_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active call found: {call_id}",
        )

    conversation_state = ConversationState(**state_data)

    # Process as empty input (triggers retry logic)
    state_machine = AgentStateMachine()
    response = await state_machine.process_input(
        state=conversation_state,
        input_text="",
        confidence=0.0,
    )

    # Save updated state
    await state_store.set(call_id, conversation_state.model_dump())

    return response
