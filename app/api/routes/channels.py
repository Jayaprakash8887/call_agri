"""
Multi-channel notification endpoints.
WhatsApp and Telegram integration.
"""

from fastapi import APIRouter, HTTPException, status, BackgroundTasks

from app.core.logging import get_logger
from app.db import get_state_store, AdvisoryDeliveryRepository
from app.models import (
    ChannelNotifyRequest,
    ChannelType,
    AdvisoryDelivery,
    Language,
)
from app.services.advisory import get_advisory_engine

logger = get_logger(__name__)
router = APIRouter()


async def send_whatsapp_notification(
    phone_hash: str,
    language: Language,
    payload: dict,
) -> bool:
    """
    Send notification via WhatsApp Business API.

    Note: This is a stub implementation.
    In production, integrate with WhatsApp Business API.
    """
    logger.info(
        "whatsapp_notification_stub",
        phone_hash=phone_hash[:10],
        language=language.value,
        payload_type=payload.get("type"),
    )

    # TODO: Implement actual WhatsApp Business API integration
    # 1. Get access token
    # 2. Prepare message template
    # 3. Send via Graph API
    # 4. Handle delivery status

    return True


async def send_telegram_notification(
    chat_id: str,
    language: Language,
    payload: dict,
) -> bool:
    """
    Send notification via Telegram Bot API.

    Note: This is a stub implementation.
    In production, integrate with Telegram Bot API.
    """
    logger.info(
        "telegram_notification_stub",
        chat_id=chat_id[:10] if chat_id else "unknown",
        language=language.value,
        payload_type=payload.get("type"),
    )

    # TODO: Implement actual Telegram Bot API integration
    # 1. Use aiogram or python-telegram-bot
    # 2. Send text or voice note
    # 3. Handle delivery confirmation

    return True


@router.post("/notify")
async def send_channel_notification(
    request: ChannelNotifyRequest,
    background_tasks: BackgroundTasks,
):
    """
    Send notification via WhatsApp or Telegram.

    Supports:
    - Voice note advisories
    - Text summaries
    - Reminder messages
    """
    logger.info(
        "channel_notification_requested",
        call_id=request.call_id,
        channel=request.channel.value,
        language=request.language.value,
    )

    state_store = get_state_store()
    state_data = await state_store.get(request.call_id)

    # Get phone_hash from state or payload
    phone_hash = request.payload.get("phone_hash", "")
    if state_data:
        phone_hash = state_data.get("phone_hash", phone_hash)

    if not phone_hash and request.channel == ChannelType.WHATSAPP:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="phone_hash required for WhatsApp notifications",
        )

    # Schedule notification in background
    if request.channel == ChannelType.WHATSAPP:
        background_tasks.add_task(
            send_whatsapp_notification,
            phone_hash=phone_hash,
            language=request.language,
            payload=request.payload,
        )
    elif request.channel == ChannelType.TELEGRAM:
        chat_id = request.payload.get("chat_id", "")
        background_tasks.add_task(
            send_telegram_notification,
            chat_id=chat_id,
            language=request.language,
            payload=request.payload,
        )

    # Record delivery if advisory
    advisory_id = request.payload.get("advisory_id")
    if advisory_id:
        await AdvisoryDeliveryRepository.create(
            AdvisoryDelivery(
                call_id=request.call_id,
                advisory_id=advisory_id,
                delivery_channel=request.channel.value,
            )
        )

    return {
        "status": "queued",
        "channel": request.channel.value,
        "call_id": request.call_id,
    }


@router.post("/advisory/{call_id}/whatsapp")
async def send_advisory_via_whatsapp(
    call_id: str,
    background_tasks: BackgroundTasks,
):
    """
    Send advisory via WhatsApp for a completed call.
    """
    state_store = get_state_store()
    state_data = await state_store.get(call_id)

    if not state_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active call found: {call_id}",
        )

    # Get context and generate advisory
    context = state_data.get("collected_answers", {})
    language = Language(state_data.get("language", "hi"))
    phone_hash = state_data.get("phone_hash", "")

    engine = get_advisory_engine()
    advisory = engine.select_advisory(context=context, language=language)

    # Send via WhatsApp
    background_tasks.add_task(
        send_whatsapp_notification,
        phone_hash=phone_hash,
        language=language,
        payload={
            "type": "advisory",
            "advisory_id": advisory.advisory_id,
            "text": advisory.text,
        },
    )

    # Record delivery
    await AdvisoryDeliveryRepository.create(
        AdvisoryDelivery(
            call_id=call_id,
            advisory_id=advisory.advisory_id,
            delivery_channel="whatsapp",
        )
    )

    return {
        "status": "queued",
        "channel": "whatsapp",
        "advisory_id": advisory.advisory_id,
    }


@router.post("/trigger-callback")
async def trigger_callback_request(
    phone_hash: str,
    language: Language = Language.HINDI,
):
    """
    Handle "Call me again" request from messaging channel.

    This would trigger an outbound call (post-pilot feature).
    """
    logger.info(
        "callback_requested",
        phone_hash=phone_hash[:10],
        language=language.value,
    )

    # TODO: Implement outbound call trigger
    # This is a post-pilot feature

    return {
        "status": "registered",
        "message": "Callback request registered. This feature is coming soon.",
    }
