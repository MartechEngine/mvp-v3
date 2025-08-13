from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models import (
    Plan,
    PlanTier,
    User,
    Organization,
    Membership,
    MemberRole,
    Subscription,
    SubscriptionStatus,
    CreditLedger,
    CreditActionType,
    CreditTransactionStatus,
    CreditPurchase,
    PurchaseStatus,
)


FREE_PLAN_NAME = "Free Trial (7 days)"
PRO_PLAN_NAME = "Pro Monthly"


def _get_or_create_plan(
    db: Session,
    *,
    name: str,
    tier: PlanTier,
    price_monthly: Decimal,
    currency: str,
    allowed_projects: int,
    monthly_credits: int,
    can_purchase_credits: bool,
) -> Plan:
    plan = db.query(Plan).filter(Plan.name == name).first()
    if plan:
        # Update if any field changed (idempotent upsert)
        plan.tier = tier
        plan.price_monthly = price_monthly
        plan.currency = currency
        plan.allowed_projects = allowed_projects
        plan.monthly_credits = monthly_credits
        plan.can_purchase_credits = can_purchase_credits
        return plan

    plan = Plan(
        name=name,
        tier=tier,
        price_monthly=price_monthly,
        currency=currency,
        allowed_projects=allowed_projects,
        monthly_credits=monthly_credits,
        can_purchase_credits=can_purchase_credits,
    )
    db.add(plan)
    return plan


def seed_plans(db: Session) -> None:
    """Seed core plans per current pricing model."""
    _get_or_create_plan(
        db,
        name=FREE_PLAN_NAME,
        tier=PlanTier.FREE,
        price_monthly=Decimal("0.00"),
        currency="USD",
        allowed_projects=1,
        monthly_credits=500,
        can_purchase_credits=False,
    )

    _get_or_create_plan(
        db,
        name=PRO_PLAN_NAME,
        tier=PlanTier.PAID,
        price_monthly=Decimal("15.00"),
        currency="USD",
        allowed_projects=5,
        monthly_credits=1500,
        can_purchase_credits=True,
    )

    db.commit()


def _get_or_create_user(db: Session, *, email: str, full_name: str, password: str) -> User:
    user = db.query(User).filter(User.email == email).first()
    if user:
        # ensure properties up to date
        user.full_name = full_name or user.full_name
        if password:
            user.hashed_password = get_password_hash(password)
        return user
    user = User(email=email, full_name=full_name or "User", hashed_password=get_password_hash(password))
    db.add(user)
    db.flush()
    return user


def _get_or_create_org(db: Session, *, owner: User, name: Optional[str] = None) -> Organization:
    # Prefer an org owned by this user
    org = (
        db.query(Organization)
        .filter(Organization.owner_id == owner.id)
        .order_by(Organization.created_at.asc())
        .first()
    )
    if org:
        return org
    org = Organization(name=name or f"{owner.full_name or 'Demo'} Org", owner_id=owner.id)
    db.add(org)
    db.flush()
    # Ensure OWNER membership
    memb = (
        db.query(Membership)
        .filter(Membership.user_id == owner.id, Membership.organization_id == org.id)
        .first()
    )
    if not memb:
        db.add(Membership(user_id=owner.id, organization_id=org.id, role=MemberRole.OWNER))
    return org


def _get_plan_by_name(db: Session, name: str) -> Optional[Plan]:
    return db.query(Plan).filter(Plan.name == name).first()


def _get_or_create_subscription(db: Session, *, organization_id, plan_id) -> Subscription:
    sub = db.query(Subscription).filter(Subscription.organization_id == organization_id).first()
    if sub:
        sub.plan_id = plan_id
        sub.status = SubscriptionStatus.ACTIVE
        sub.last_refill_at = sub.last_refill_at or datetime.now(timezone.utc)
        sub.billing_cycle_anchor_at = sub.billing_cycle_anchor_at or datetime.now(timezone.utc)
        sub.trial_ends_at = None
        return sub
    sub = Subscription(
        organization_id=organization_id,
        plan_id=plan_id,
        status=SubscriptionStatus.ACTIVE,
        last_refill_at=datetime.now(timezone.utc),
        billing_cycle_anchor_at=datetime.now(timezone.utc),
        trial_ends_at=None,
        provider_subscription_id="SEED-SUBSCRIPTION",
    )
    db.add(sub)
    return sub


def _get_or_create_purchase_and_ledger(
    db: Session,
    *,
    organization_id,
    user_id,
    amount_usd: Decimal,
    price_per_credit_usd: Decimal = Decimal("0.10"),
) -> CreditPurchase:
    provider_order_id = f"SEED-ADDON-{int(amount_usd):02d}USD"
    purchase = db.query(CreditPurchase).filter(CreditPurchase.provider_order_id == provider_order_id).first()
    if purchase:
        return purchase

    credits = int((amount_usd / price_per_credit_usd).to_integral_value())

    purchase = CreditPurchase(
        organization_id=organization_id,
        user_id=user_id,
        provider_order_id=provider_order_id,
        status=PurchaseStatus.COMPLETED,
        amount_paid=amount_usd,
        currency="USD",
        credits_granted=credits,
    )
    db.add(purchase)
    db.flush()

    # Create corresponding ledger entry
    ledger = CreditLedger(
        organization_id=organization_id,
        user_id=user_id,
        amount=credits,
        action_type=CreditActionType.REFILL,
        status=CreditTransactionStatus.CONSUMED,
        reference_id=str(purchase.id),
        reason=None,
    )
    db.add(ledger)
    return purchase


def seed_demo_tenant(
    db: Session,
    *,
    email: str,
    password: str,
    full_name: Optional[str] = None,
    addon_amount_usd: Decimal = Decimal("100.00"),
) -> None:
    """Seed a demo user/org/subscription and a $100 add-on credit purchase."""
    # Ensure plans exist first
    seed_plans(db)

    user = _get_or_create_user(db, email=email, full_name=full_name or "Demo User", password=password)
    org = _get_or_create_org(db, owner=user, name=f"{user.full_name or 'Demo'} Org")

    pro_plan = _get_plan_by_name(db, PRO_PLAN_NAME)
    if not pro_plan:
        raise RuntimeError("Pro plan not found after seeding")

    _get_or_create_subscription(db, organization_id=org.id, plan_id=pro_plan.id)

    # Seed $100 add-on purchase and ledger
    _get_or_create_purchase_and_ledger(
        db,
        organization_id=org.id,
        user_id=user.id,
        amount_usd=addon_amount_usd,
    )

    db.commit()
