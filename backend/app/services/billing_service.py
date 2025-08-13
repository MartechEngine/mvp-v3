from __future__ import annotations

import logging
from decimal import Decimal
from typing import List, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.models import (
    Plan as PlanModel,
    Subscription as SubscriptionModel,
    SubscriptionStatus,
    CreditPurchase as CreditPurchaseModel,
    PurchaseStatus,
    CreditLedger as CreditLedgerModel,
)
from app.models.user import User as UserModel
from app.services.payment_gateway_service import PaymentGatewayService, PaymentOrder

logger = logging.getLogger(__name__)


PRICE_PER_CREDIT_USD = Decimal("0.10")


class BillingService:
    """Business logic for plans, subscriptions, purchases, and billing history."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_plans(self) -> List[PlanModel]:
        return (
            self.db.query(PlanModel)
            .order_by(PlanModel.tier.asc(), PlanModel.price_monthly.asc())
            .all()
        )

    def get_subscription_for_org(self, organization_id) -> Optional[SubscriptionModel]:
        return (
            self.db.query(SubscriptionModel)
            .options(joinedload(SubscriptionModel.plan))
            .filter(SubscriptionModel.organization_id == organization_id)
            .first()
        )

    def initiate_credit_purchase(
        self,
        *,
        organization_id,
        user: UserModel,
        amount_usd: Decimal,
        idempotency_key: Optional[str] = None,
    ) -> Tuple[CreditPurchaseModel, PaymentOrder]:
        # Validate subscription
        subscription = self.get_subscription_for_org(organization_id)
        if not subscription:
            raise ValueError("No active subscription found")
        if subscription.status != SubscriptionStatus.ACTIVE:
            raise ValueError("Subscription is not active")
        if not subscription.plan.can_purchase_credits:
            raise ValueError("Current plan does not allow add-on credits")

        # If idempotency key is provided and an existing purchase exists, return it
        if idempotency_key:
            existing = (
                self.db.query(CreditPurchaseModel)
                .filter(CreditPurchaseModel.idempotency_key == idempotency_key)
                .first()
            )
            if existing:
                # Return existing order details without creating a new one
                existing_order_id = existing.provider_order_id
                order = PaymentOrder(order_id=existing_order_id, payment_url=None, expires_at=None)
                return existing, order

        credits = int((amount_usd / PRICE_PER_CREDIT_USD).to_integral_value())
        if credits <= 0:
            raise ValueError("Amount too low to purchase credits")

        purchase = CreditPurchaseModel(
            organization_id=organization_id,
            user_id=user.id,
            status=PurchaseStatus.PENDING,
            amount_paid=amount_usd,
            currency="USD",
            credits_granted=credits,
            idempotency_key=idempotency_key,
        )
        self.db.add(purchase)
        try:
            self.db.flush()
        except IntegrityError:
            # Likely idempotency_key unique conflict due to race; fetch existing and return
            self.db.rollback()
            if idempotency_key:
                existing = (
                    self.db.query(CreditPurchaseModel)
                    .filter(CreditPurchaseModel.idempotency_key == idempotency_key)
                    .first()
                )
                if existing:
                    existing_order_id = existing.provider_order_id
                    order = PaymentOrder(order_id=existing_order_id, payment_url=None, expires_at=None)
                    return existing, order
            # If not resolvable, re-raise
            raise

        gateway = PaymentGatewayService(self.db)
        order = gateway.create_credit_purchase_order(
            purchase_id=str(purchase.id),
            amount=amount_usd,
            currency=purchase.currency,
            description=f"Credit purchase for org {organization_id}",
            user_email=user.email,
            organization_id=str(organization_id),
        )

        purchase.provider_order_id = order.order_id
        self.db.commit()
        self.db.refresh(purchase)
        return purchase, order

    def get_billing_history(self, organization_id, limit: int = 200) -> List[CreditLedgerModel]:
        return (
            self.db.query(CreditLedgerModel)
            .filter(CreditLedgerModel.organization_id == organization_id)
            .order_by(CreditLedgerModel.created_at.desc())
            .limit(limit)
            .all()
        )

    def get_billing_history_paginated(
        self, organization_id, *, page: int = 1, per_page: int = 20
    ) -> Tuple[List[CreditLedgerModel], int, int, int, int]:
        """
        Returns (items, total, page, per_page, pages)
        """
        if page < 1:
            page = 1
        if per_page < 1:
            per_page = 20
        if per_page > 100:
            per_page = 100

        q = self.db.query(CreditLedgerModel).filter(
            CreditLedgerModel.organization_id == organization_id
        )
        total = self.db.query(func.count(CreditLedgerModel.id)).filter(
            CreditLedgerModel.organization_id == organization_id
        ).scalar() or 0

        items = (
            q.order_by(CreditLedgerModel.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )
        pages = (total + per_page - 1) // per_page if per_page else 0
        return items, total, page, per_page, pages
