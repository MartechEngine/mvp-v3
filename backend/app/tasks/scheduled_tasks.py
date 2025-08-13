import logging
from datetime import datetime, timedelta, timezone

from celery import shared_task
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.core.database import SessionLocal
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.plan import Plan, PlanTier
from app.services.credit_service import CreditService
from app.models.credit_ledger import CreditActionType

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def run_trial_expiration_check(self) -> int:
    """
    Mark subscriptions as TRIAL_EXPIRED when trial_ends_at has passed.
    Returns the count of subscriptions updated.
    """
    db: Session = SessionLocal()
    updated = 0
    now = datetime.now(timezone.utc)
    try:
        # Fetch candidates
        candidates = (
            db.query(Subscription)
            .filter(
                and_(
                    Subscription.status == SubscriptionStatus.TRIALING,
                    Subscription.trial_ends_at.isnot(None),
                    Subscription.trial_ends_at < now,
                )
            )
            .all()
        )

        for sub in candidates:
            try:
                with db.begin():
                    # Lock the subscription row
                    s = (
                        db.query(Subscription)
                        .filter(Subscription.id == sub.id)
                        .with_for_update()
                        .one()
                    )
                    if (
                        s.status == SubscriptionStatus.TRIALING
                        and s.trial_ends_at is not None
                        and s.trial_ends_at < now
                    ):
                        s.status = SubscriptionStatus.TRIAL_EXPIRED
                        updated += 1
                        logger.info("Subscription %s moved to TRIAL_EXPIRED", s.id)
            except Exception:
                logger.exception("Failed to process trial expiration for %s", sub.id)
                # continue to next subscription without failing the task run
        return updated
    except Exception as e:
        logger.error("Error in run_trial_expiration_check: %s", e, exc_info=True)
        raise self.retry(exc=e)
    finally:
        db.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def run_monthly_refill(self) -> int:
    """
    Refill monthly credits for ACTIVE paid subscriptions once every 30 days.
    Returns the count of subscriptions refilled.
    """
    db: Session = SessionLocal()
    refilled = 0
    now = datetime.now(timezone.utc)
    THIRTY_DAYS = timedelta(days=30)

    try:
        # Join Plan to filter paid plans and fetch monthly_credits
        subs = (
            db.query(Subscription)
            .join(Plan, Subscription.plan_id == Plan.id)
            .filter(
                and_(
                    Subscription.status == SubscriptionStatus.ACTIVE,
                    Plan.tier == PlanTier.PAID,
                    Plan.monthly_credits > 0,
                )
            )
            .all()
        )

        credit_service = CreditService(db)

        for sub in subs:
            try:
                with db.begin():
                    s = (
                        db.query(Subscription)
                        .filter(Subscription.id == sub.id)
                        .with_for_update()
                        .one()
                    )
                    plan = db.query(Plan).filter(Plan.id == s.plan_id).one()

                    # Determine eligibility
                    anchor = s.last_refill_at or s.billing_cycle_anchor_at
                    if anchor is None or (now - anchor) >= THIRTY_DAYS:
                        # Refill credits
                        credit_service.add_credits(
                            organization_id=s.organization_id,
                            amount=int(plan.monthly_credits),
                            action_type=CreditActionType.REFILL,
                            description=f"Monthly refill for plan '{plan.name}'",
                        )
                        s.last_refill_at = now
                        # Initialize anchor if missing
                        if s.billing_cycle_anchor_at is None:
                            s.billing_cycle_anchor_at = now
                        refilled += 1
                        logger.info(
                            "Refilled %s credits for subscription %s (org %s)",
                            plan.monthly_credits,
                            s.id,
                            s.organization_id,
                        )
            except Exception:
                logger.exception(
                    "Failed monthly refill for subscription %s", sub.id
                )
        return refilled
    except Exception as e:
        logger.error("Error in run_monthly_refill: %s", e, exc_info=True)
        raise self.retry(exc=e)
    finally:
        db.close()
