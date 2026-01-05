"""
Call management endpoints.
Handles call lifecycle: start, end, status.
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException, status

from app.core.logging import get_logger
from app.db import (
    CallSessionRepository,
    ConsentLogRepository,
    FarmerResponseRepository,
    get_state_store,
)
from app.models import (
    StartCallRequest,
    StartCallResponse,
    EndCallRequest,
    CallSession,
    ConversationState,
    FarmerResponse,
)
from app.services.agent import AgentStateMachine

logger = get_logger(__name__)
router = APIRouter()


@router.post("/start", response_model=StartCallResponse)
async def start_call(request: StartCallRequest):
    """
    Start a new call session.

    This is called when a call connects (inbound or outbound).
    Initializes the conversation state and returns the first prompt.
    """
    logger.info(
        "call_start_requested",
        call_id=request.call_id,
        direction=request.direction.value,
    )

    state_store = get_state_store()

    # Check if call already exists
    if await state_store.exists(request.call_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Call {request.call_id} already exists",
        )

    # Create call session in database
    session = CallSession(
        call_id=request.call_id,
        phone_hash=request.phone_hash,
        direction=request.direction,
        start_time=request.timestamp,
    )
    await CallSessionRepository.create(session)

    # Initialize conversation state
    conversation_state = ConversationState(call_id=request.call_id)

    # Start the state machine
    state_machine = AgentStateMachine()
    response = await state_machine.start(conversation_state)

    # Save state to Redis
    await state_store.set(request.call_id, conversation_state.model_dump())

    logger.info(
        "call_started",
        call_id=request.call_id,
        initial_state=response.agent_state.value,
    )

    return response


@router.post("/end")
async def end_call(request: EndCallRequest):
    """
    End a call session.

    This is called when a call disconnects.
    Persists final state and collected data.
    """
    logger.info(
        "call_end_requested",
        call_id=request.call_id,
        duration=request.duration,
        status=request.completion_status.value,
    )

    state_store = get_state_store()

    # Get conversation state
    state_data = await state_store.get(request.call_id)

    if state_data:
        # Convert collected answers to FarmerResponse records
        collected = state_data.get("collected_answers", {})
        responses = []
        for key, value in collected.items():
            responses.append(
                FarmerResponse(
                    call_id=request.call_id,
                    question_key=key,
                    answer=value,
                    confidence=0.9,  # Default confidence
                )
            )

        if responses:
            await FarmerResponseRepository.create_many(responses)

        # Delete state from Redis
        await state_store.delete(request.call_id)

    # Update call session in database
    await CallSessionRepository.end_session(
        call_id=request.call_id,
        duration_sec=request.duration,
        completion_status=request.completion_status,
    )

    logger.info(
        "call_ended",
        call_id=request.call_id,
        duration=request.duration,
    )

    return {"status": "ended", "call_id": request.call_id}


@router.get("/status/{call_id}")
async def get_call_status(call_id: str):
    """Get the current status of a call."""
    state_store = get_state_store()

    # Check Redis for active call
    state_data = await state_store.get(call_id)

    if state_data:
        return {
            "call_id": call_id,
            "active": True,
            "current_state": state_data.get("current_state"),
            "language": state_data.get("language"),
            "consent_status": state_data.get("consent_status"),
        }

    # Check database for completed call
    session = await CallSessionRepository.get_by_call_id(call_id)

    if session:
        return {
            "call_id": call_id,
            "active": False,
            "completion_status": session.completion_status,
            "duration_sec": session.duration_sec,
            "language": session.language,
        }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Call {call_id} not found",
    )


@router.get("/history")
async def get_call_history(limit: int = 50):
    """Get recent call history."""
    sessions = await CallSessionRepository.get_recent(limit=limit)
    return {
        "count": len(sessions),
        "calls": [s.model_dump() for s in sessions],
    }
