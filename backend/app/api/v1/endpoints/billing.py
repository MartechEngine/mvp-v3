from __future__ import annotations

import logging
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Header, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.v1.dependencies.auth_deps import get_current_active_user
from app.schemas.common_schemas import APISuccessResponse, PaginatedResponse
from app.schemas.billing_schemas import (
    Plan as PlanSchema,
    Subscription as SubscriptionSchema,
    CreditPurchaseRequest,
    CreditPurchaseInitiation,
    CreditLedgerEntry as CreditLedgerEntrySchema,
)
from app.services.billing_service import BillingService
from app.models.user import User as UserModel

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/plans",
    response_model=APISuccessResponse[List[PlanSchema]],
    summary="List available plans",
)
def list_plans(db: Session = Depends(get_db)) -> Any:
    svc = BillingService(db)
    plans = svc.list_plans()
    return APISuccessResponse(data=plans)


@router.get(
    "/subscription",
    response_model=APISuccessResponse[Optional[SubscriptionSchema]],
    summary="Get current organization's subscription status",
)
def get_subscription(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
) -> Any:
    if not current_user.memberships:
        # No org associated
        return APISuccessResponse(data=None, message="No organization found for user")

    org_id = current_user.memberships[0].organization_id
    svc = BillingService(db)
    subscription = svc.get_subscription_for_org(org_id)
    return APISuccessResponse(data=subscription)


@router.post(
    "/credits/purchase",
    response_model=APISuccessResponse[CreditPurchaseInitiation],
    summary="Initiate add-on credit purchase",
)
def initiate_credit_purchase(
    req: CreditPurchaseRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
) -> Any:
    if not current_user.memberships:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User has no organization")

    org_id = current_user.memberships[0].organization_id
    svc = BillingService(db)
    try:
        purchase, order = svc.initiate_credit_purchase(
            organization_id=org_id,
            user=current_user,
            amount_usd=req.amount_usd,
            idempotency_key=idempotency_key,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    response = CreditPurchaseInitiation(
        purchase_id=purchase.id,
        provider_order_id=purchase.provider_order_id,
        amount=purchase.amount_paid,
        currency=purchase.currency,
        credits_to_be_granted=purchase.credits_granted,
        payment_url=order.payment_url,
        expires_at=order.expires_at,
    )

    return APISuccessResponse(data=response, message="Purchase initiated")


@router.get(
    "/history",
    response_model=APISuccessResponse[PaginatedResponse[CreditLedgerEntrySchema]],
    summary="Get credit ledger history for current organization (paginated)",
)
def get_billing_history(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> Any:
    if not current_user.memberships:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User has no organization")

    org_id = current_user.memberships[0].organization_id
    svc = BillingService(db)
    items, total, page, per_page, pages = svc.get_billing_history_paginated(org_id, page=page, per_page=per_page)
    payload = PaginatedResponse[CreditLedgerEntrySchema](
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )
    return APISuccessResponse(data=payload)
