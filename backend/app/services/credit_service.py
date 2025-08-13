import logging
from typing import Optional

from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.models.credit_ledger import (
    CreditActionType,
    CreditLedger,
    CreditTransactionStatus,
)
from app.core.exceptions import InsufficientCreditsError

logger = logging.getLogger(__name__)


class CreditService:
    """
    Service for managing the immutable credit ledger with reserve/consume/refund lifecycle.

    - Immutable ledger: append-only transactions
    - Lifecycle: Reserve -> Consume -> Refund (if needed)
    - Concurrency-safety via DB row-level locking
    - No commits here; API layer controls transactions
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_available_balance(self, organization_id: str) -> int:
        """Available = total CONSUMED - total RESERVED (reserved are negative)."""
        consumed_balance: int = self.db.query(
            func.coalesce(func.sum(CreditLedger.amount), 0)
        ).filter(
            and_(
                CreditLedger.organization_id == organization_id,
                CreditLedger.status == CreditTransactionStatus.CONSUMED,
            )
        ).scalar()  # type: ignore[assignment]

        reserved_balance: int = self.db.query(
            func.coalesce(func.sum(CreditLedger.amount), 0)
        ).filter(
            and_(
                CreditLedger.organization_id == organization_id,
                CreditLedger.status == CreditTransactionStatus.RESERVED,
            )
        ).scalar()  # type: ignore[assignment]

        return int(consumed_balance) + int(reserved_balance)

    def get_total_balance(self, organization_id: str) -> int:
        """Total = sum of all CONSUMED transactions (includes additions and deductions)."""
        balance: int = self.db.query(
            func.coalesce(func.sum(CreditLedger.amount), 0)
        ).filter(
            and_(
                CreditLedger.organization_id == organization_id,
                CreditLedger.status == CreditTransactionStatus.CONSUMED,
            )
        ).scalar()  # type: ignore[assignment]
        return int(balance)

    def has_sufficient_balance(self, organization_id: str, required_amount: int) -> bool:
        """Pre-authorization check for available balance."""
        return self.get_available_balance(organization_id) >= required_amount

    def reserve_credits(
        self,
        organization_id: str,
        amount: int,
        action_type: CreditActionType,
        description: str = "",
        user_id: Optional[str] = None,
        reference_id: Optional[str] = None,
    ) -> CreditLedger:
        """
        Reserve credits for a pending operation (creates a RESERVED transaction).
        Negative amount is recorded for reservation.
        """
        if amount <= 0:
            raise ValueError("Reservation amount must be positive.")

        # Lock organization to ensure consistent balance check under concurrency
        org: Optional[Organization] = (
            self.db.query(Organization)
            .filter(Organization.id == organization_id)
            .with_for_update()
            .first()
        )
        if not org:
            raise ValueError("Organization not found.")

        available_balance = self.get_available_balance(organization_id)
        if available_balance < amount:
            raise InsufficientCreditsError(
                f"Insufficient available credits. Required: {amount}, Available: {available_balance}"
            )

        reservation = CreditLedger(
            organization_id=organization_id,
            amount=-amount,  # negative for reservation
            action_type=action_type,
            status=CreditTransactionStatus.RESERVED,
            description=description,
            user_id=user_id,
            reference_id=reference_id,
        )
        self.db.add(reservation)
        self.db.flush()  # populate reservation.id

        logger.info(
            "Reserved %s credits for org %s (action=%s)", amount, organization_id, action_type.value
        )
        return reservation

    def consume_reservation(self, reservation_id: str) -> CreditLedger:
        """Mark a RESERVED transaction as CONSUMED after success."""
        reservation = (
            self.db.query(CreditLedger).filter(CreditLedger.id == reservation_id).first()
        )
        if not reservation:
            raise ValueError(f"Reservation {reservation_id} not found")
        if reservation.status != CreditTransactionStatus.RESERVED:
            raise ValueError(
                f"Cannot consume reservation {reservation_id} with status {reservation.status}"
            )

        reservation.status = CreditTransactionStatus.CONSUMED
        logger.info(
            "Consumed reservation %s for %s credits",
            reservation_id,
            abs(reservation.amount),
        )
        return reservation

    def refund_reservation(self, reservation_id: str, reason: str) -> CreditLedger:
        """
        Refund a reservation after failure. Marks original as REFUNDED and creates
        a positive CONSUMED transaction to restore balance.
        """
        reservation = (
            self.db.query(CreditLedger).filter(CreditLedger.id == reservation_id).first()
        )
        if not reservation:
            raise ValueError(f"Reservation {reservation_id} not found")
        if reservation.status not in (
            CreditTransactionStatus.RESERVED,
            CreditTransactionStatus.FAILED,
        ):
            raise ValueError(
                f"Cannot refund reservation {reservation_id} with status {reservation.status}"
            )

        # Mark the original reservation as refunded
        reservation.status = CreditTransactionStatus.REFUNDED
        reservation.reason = reason

        refund = CreditLedger(
            organization_id=reservation.organization_id,
            amount=abs(reservation.amount),  # positive to restore
            action_type=CreditActionType.REFUND,
            status=CreditTransactionStatus.CONSUMED,
            description=f"Refund for failed {reservation.action_type.value}: {reason}",
            user_id=reservation.user_id,
            reference_id=reservation.reference_id,
            retry_of_ledger_id=reservation.id,
        )
        self.db.add(refund)
        self.db.flush()

        logger.info(
            "Refunded reservation %s for %s credits (reason=%s)",
            reservation_id,
            abs(reservation.amount),
            reason,
        )
        return refund

    def add_credits(
        self,
        organization_id: str,
        amount: int,
        action_type: CreditActionType,
        description: str = "",
        user_id: Optional[str] = None,
        reference_id: Optional[str] = None,
    ) -> CreditLedger:
        """Add credits to an organization (refills, purchases, bonuses)."""
        if amount <= 0:
            raise ValueError("Credit amount must be positive.")

        credit_entry = CreditLedger(
            organization_id=organization_id,
            amount=amount,
            action_type=action_type,
            status=CreditTransactionStatus.CONSUMED,  # immediately available
            description=description,
            user_id=user_id,
            reference_id=reference_id,
        )
        self.db.add(credit_entry)
        self.db.flush()

        logger.info(
            "Added %s credits to org %s (action=%s)", amount, organization_id, action_type.value
        )
        return credit_entry
