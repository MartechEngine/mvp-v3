import logging
from typing import Dict, Any

from celery import shared_task
from app.core.celery_app import celery_app  # noqa: F401 - ensure Celery app is initialized
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.services.subscription_service import SubscriptionService
from app.services.credit_service import CreditService
from app.models.credit_purchase import CreditPurchase, PurchaseStatus
from app.models.credit_ledger import CreditActionType

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def process_payment_webhook(self, event_payload: Dict[str, Any], signature: str) -> None:
    """
    Asynchronous task to process payment webhooks.
    Performs DB operations and calls services in a transaction.
    """
    db: Session = SessionLocal()
    try:
        event_type = event_payload.get("event")

        if event_type == "order.paid":
            order_id = (
                event_payload.get("payload", {})
                .get("order", {})
                .get("entity", {})
                .get("id")
            )

            if not order_id:
                logger.warning("order.paid webhook missing order id")
                return

            sub_service = SubscriptionService(db)
            credit_service = CreditService(db)

            with db.begin():
                purchase = (
                    db.query(CreditPurchase)
                    .filter(
                        CreditPurchase.provider_order_id == order_id,
                        CreditPurchase.status == PurchaseStatus.PENDING,
                    )
                    .with_for_update()
                    .first()
                )

                if purchase:
                    # Use REFILL to avoid enum migration; description references purchase
                    credit_service.add_credits(
                        organization_id=purchase.organization_id,
                        user_id=purchase.user_id,
                        amount=purchase.credits_granted,
                        action_type=CreditActionType.REFILL,
                        description=f"Purchase for order {order_id}",
                        reference_id=str(purchase.id),
                    )
                    purchase.status = PurchaseStatus.COMPLETED
                    logger.info(
                        "Credit purchase %s completed for order %s.", purchase.id, order_id
                    )
                else:
                    logger.warning(
                        "Received webhook for unknown or already processed order: %s",
                        order_id,
                    )
        # TODO: handle subscription lifecycle events (e.g., subscription.activated)

    except Exception as e:
        logger.error("Error processing webhook payload: %s", e, exc_info=True)
        raise self.retry(exc=e)
    finally:
        db.close()
