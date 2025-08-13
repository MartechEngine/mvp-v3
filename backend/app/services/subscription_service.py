import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.models.plan import Plan, PlanTier
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.credit_ledger import CreditActionType
from app.services.credit_service import CreditService

logger = logging.getLogger(__name__)


class SubscriptionService:
    """Service for managing the subscription lifecycle."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.credit_service = CreditService(db)

    def create_trial_subscription(self, organization: Organization, user_id: str) -> Subscription:
        """
        Create a 7-day trial subscription and grant initial credits from the free plan.
        """
        if organization.subscription:
            raise ValueError("Organization already has a subscription.")

        trial_plan: Optional[Plan] = (
            self.db.query(Plan).filter(Plan.tier == PlanTier.FREE).first()
        )
        if not trial_plan:
            raise RuntimeError("Free trial plan not configured in the system.")

        trial_ends = datetime.now(timezone.utc) + timedelta(days=7)

        new_subscription = Subscription(
            organization_id=organization.id,
            plan_id=trial_plan.id,
            status=SubscriptionStatus.TRIALING,
            trial_ends_at=trial_ends,
        )
        self.db.add(new_subscription)

        # Grant signup credits
        self.credit_service.add_credits(
            organization_id=organization.id,
            user_id=user_id,
            amount=trial_plan.monthly_credits,
            action_type=CreditActionType.SIGNUP_BONUS,
            description=f"One-time credits for '{trial_plan.name}'.",
        )

        logger.info("Trial subscription created for org %s.", organization.id)
        return new_subscription

    def upgrade_subscription(
        self, organization_id: str, new_plan_id: str, provider_sub_id: str
    ) -> Subscription:
        """
        Upgrade an organization to a paid plan (typically via webhook callback).
        Locks the subscription row for update.
        """
        subscription = (
            self.db.query(Subscription)
            .filter(Subscription.organization_id == organization_id)
            .with_for_update()
            .one()
        )

        subscription.plan_id = new_plan_id
        subscription.status = SubscriptionStatus.ACTIVE
        subscription.provider_subscription_id = provider_sub_id
        subscription.trial_ends_at = None

        # TODO: Grant initial monthly credits for the new plan cycle.

        logger.info(
            "Subscription for org %s upgraded to plan %s.", organization_id, new_plan_id
        )
        return subscription
