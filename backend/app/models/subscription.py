import enum
from sqlalchemy import Column, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship

from app.models.base import Base, BaseMixin


class SubscriptionStatus(str, enum.Enum):
    TRIALING = "TRIALING"
    ACTIVE = "ACTIVE"
    TRIAL_EXPIRED = "TRIAL_EXPIRED"
    CANCELLED = "CANCELLED"


class Subscription(Base, BaseMixin):
    __tablename__ = 'subscriptions'

    organization_id = Column(BaseMixin.id.type, ForeignKey('organizations.id', ondelete="CASCADE"), nullable=False, unique=True)
    plan_id = Column(BaseMixin.id.type, ForeignKey('plans.id', ondelete="RESTRICT"), nullable=False)

    status = Column(Enum(SubscriptionStatus), nullable=False, default=SubscriptionStatus.TRIALING)

    # The timestamp when the trial period ends.
    trial_ends_at = Column(DateTime(timezone=True), nullable=True)

    # External ID from the payment provider (e.g., subscription_id)
    provider_subscription_id = Column(String, nullable=True, unique=True)

    # Billing cycle tracking for monthly credit refills
    last_refill_at = Column(DateTime(timezone=True), nullable=True, index=True)
    billing_cycle_anchor_at = Column(DateTime(timezone=True), nullable=True, index=True)

    organization = relationship("Organization", back_populates="subscription")
    plan = relationship("Plan")
