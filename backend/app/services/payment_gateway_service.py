from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import uuid4

from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


@dataclass
class PaymentOrder:
    order_id: str
    payment_url: Optional[str] = None
    expires_at: Optional[datetime] = None


class PaymentGatewayService:
    """
    Dev stub for payment gateway integration (e.g., Razorpay).

    In development, we do NOT call any external provider. We just generate
    a unique provider order_id and optionally return a placeholder payment URL.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_credit_purchase_order(
        self,
        *,
        purchase_id: str,
        amount: Decimal,
        currency: str,
        description: str,
        user_email: str,
        organization_id: str,
    ) -> PaymentOrder:
        # For dev: generate a deterministic-looking provider order id
        provider_order_id = f"order_{uuid4().hex[:24]}"
        logger.info(
            "[DEV] Created payment order: purchase_id=%s order_id=%s amount=%s %s org=%s",
            purchase_id,
            provider_order_id,
            amount,
            currency,
            organization_id,
        )
        # No real payment URL in dev; the frontend can redirect to a hosted checkout in prod
        return PaymentOrder(order_id=provider_order_id, payment_url=None, expires_at=None)
