from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

from app.models.plan import PlanTier
from app.models.subscription import SubscriptionStatus
from app.models.credit_ledger import CreditActionType


# --- Response Schemas ---

class Plan(BaseModel):
    id: UUID
    name: str
    tier: PlanTier
    price_monthly: Decimal
    currency: str
    allowed_projects: int
    monthly_credits: int
    can_purchase_credits: bool

    model_config = ConfigDict(from_attributes=True)


class Subscription(BaseModel):
    id: UUID
    status: SubscriptionStatus
    trial_ends_at: Optional[datetime]
    plan: Plan

    model_config = ConfigDict(from_attributes=True)


class CreditPurchaseInitiation(BaseModel):
    """Response when initiating a credit purchase."""
    purchase_id: UUID
    provider_order_id: str
    amount: Decimal
    currency: str = Field(default="USD")
    credits_to_be_granted: int
    payment_url: Optional[str] = None
    expires_at: Optional[datetime] = None


class CreditLedgerEntry(BaseModel):
    id: UUID
    amount: int
    action_type: CreditActionType
    description: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Request Schemas ---

class CreditPurchaseRequest(BaseModel):
    """Request to purchase add-on credits by dollar amount.

    We keep dev simple: 1 credit = $0.10 (USD). Frontend can present presets ($10/$50/$100).
    """
    amount_usd: Decimal = Field(gt=0, description="Dollar amount to purchase in USD, e.g., 10.00")

