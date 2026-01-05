"""
Advisory generation endpoints.
"""

from fastapi import APIRouter, HTTPException, status

from app.core.logging import get_logger
from app.db import get_state_store, AdvisoryDeliveryRepository
from app.models import (
    GenerateAdvisoryRequest,
    AdvisoryResponse,
    AdvisoryDelivery,
    Language,
)
from app.services.advisory import get_advisory_engine

logger = get_logger(__name__)
router = APIRouter()


@router.post("/generate", response_model=AdvisoryResponse)
async def generate_advisory(request: GenerateAdvisoryRequest):
    """
    Generate an advisory based on farmer context.

    Uses rule-based selection (no ML in MVP).
    """
    logger.info(
        "advisory_generation_requested",
        language=request.language.value,
        context=request.context,
    )

    engine = get_advisory_engine()
    advisory = engine.select_advisory(
        context=request.context,
        language=request.language,
    )

    return AdvisoryResponse(
        advisory_id=advisory.advisory_id,
        text=advisory.text,
        duration_sec=advisory.duration_sec,
    )


@router.post("/deliver/{call_id}")
async def deliver_advisory(call_id: str):
    """
    Select and deliver advisory for an active call.

    Uses collected answers from conversation state.
    """
    logger.info("advisory_delivery_requested", call_id=call_id)

    state_store = get_state_store()
    state_data = await state_store.get(call_id)

    if not state_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active call found: {call_id}",
        )

    # Get collected answers as context
    context = state_data.get("collected_answers", {})
    language = Language(state_data.get("language", "hi"))

    # Generate advisory
    engine = get_advisory_engine()
    advisory = engine.select_advisory(context=context, language=language)

    # Record delivery
    await AdvisoryDeliveryRepository.create(
        AdvisoryDelivery(
            call_id=call_id,
            advisory_id=advisory.advisory_id,
            delivery_channel="call",
        )
    )

    return {
        "call_id": call_id,
        "advisory": {
            "advisory_id": advisory.advisory_id,
            "text": advisory.text,
            "category": advisory.category.value,
            "duration_sec": advisory.duration_sec,
        },
    }


@router.get("/list")
async def list_advisories(language: Language = Language.HINDI):
    """
    List all available advisories in a language.
    """
    engine = get_advisory_engine()
    advisories = engine.get_all_advisories(language=language)

    return {
        "language": language.value,
        "advisories": [
            {
                "advisory_id": a.advisory_id,
                "category": a.category.value,
                "text": a.text,
                "duration_sec": a.duration_sec,
            }
            for a in advisories
        ],
    }


@router.get("/stats")
async def get_advisory_stats():
    """
    Get advisory delivery statistics.
    """
    stats = await AdvisoryDeliveryRepository.get_delivery_stats()
    return {"delivery_counts": stats}
