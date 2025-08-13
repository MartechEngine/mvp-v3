import hashlib
import hmac
import logging
from json import JSONDecodeError
from typing import Optional

from fastapi import APIRouter, Header, HTTPException, Request, status

from app.core.config import settings
from app.tasks.billing_tasks import process_payment_webhook

logger = logging.getLogger(__name__)
router = APIRouter()


class WebhookSignatureVerifier:
    """Verify webhook signatures from payment providers (Razorpay)."""

    @staticmethod
    def verify_razorpay_signature(payload_body: bytes, signature: str, webhook_secret: str) -> bool:
        if not signature or not webhook_secret:
            return False
        try:
            expected_signature = hmac.new(
                webhook_secret.encode("utf-8"), payload_body, hashlib.sha256
            ).hexdigest()
            return hmac.compare_digest(signature, expected_signature)
        except Exception as e:
            logger.error("Error verifying webhook signature: %s", e)
            return False


@router.post("/payments", status_code=status.HTTP_200_OK, include_in_schema=False)
async def handle_payment_webhook(
    request: Request, x_razorpay_signature: Optional[str] = Header(None)
):
    """
    Receives, verifies, and dispatches webhooks for asynchronous processing.
    """
    body = await request.body()

    # Require signature
    if not x_razorpay_signature:
        logger.warning("Webhook received without signature header")
        raise HTTPException(status_code=400, detail="Missing signature header")

    webhook_secret = (
        settings.RAZORPAY_WEBHOOK_SECRET.get_secret_value()
        if settings.RAZORPAY_WEBHOOK_SECRET
        else None
    )
    if not webhook_secret:
        logger.error("RAZORPAY_WEBHOOK_SECRET not configured")
        raise HTTPException(status_code=500, detail="Webhook verification not configured")

    if not WebhookSignatureVerifier.verify_razorpay_signature(
        body, x_razorpay_signature, webhook_secret
    ):
        logger.warning(
            "Invalid webhook signature received from IP: %s",
            request.client.host if request.client else "unknown",
        )
        raise HTTPException(status_code=400, detail="Invalid signature")

    try:
        payload = await request.json()
    except JSONDecodeError:
        logger.warning("Invalid JSON payload received in webhook")
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    # Dispatch asynchronously to Celery worker
    process_payment_webhook.delay(event_payload=payload, signature=x_razorpay_signature)

    logger.info("Payment webhook acknowledged and dispatched for processing.")
    return {"status": "acknowledged"}
