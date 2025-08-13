import enum
from sqlalchemy import Column, Integer, String, ForeignKey, Text, Enum, Index
from sqlalchemy.orm import relationship

from app.models.base import Base, BaseMixin


class CreditActionType(str, enum.Enum):
    SCAN = "SCAN"
    GENERATION = "GENERATION"
    REFILL = "REFILL"
    REFUND = "REFUND"
    SIGNUP_BONUS = "SIGNUP_BONUS"


class CreditTransactionStatus(str, enum.Enum):
    RESERVED = "RESERVED"
    CONSUMED = "CONSUMED"
    REFUNDED = "REFUNDED"
    FAILED = "FAILED"


class CreditLedger(Base, BaseMixin):
    __tablename__ = 'credit_ledger'

    organization_id = Column(BaseMixin.id.type, ForeignKey('organizations.id', ondelete="RESTRICT"), nullable=False, index=True)
    user_id = Column(BaseMixin.id.type, ForeignKey('users.id', ondelete="SET NULL"), nullable=True)

    # The amount of credits added or removed. Positive for additions, negative for deductions.
    amount = Column(Integer, nullable=False)

    action_type = Column(Enum(CreditActionType), nullable=False, index=True)
    status = Column(Enum(CreditTransactionStatus), nullable=False, default=CreditTransactionStatus.RESERVED, index=True)

    # Reference to the source record
    reference_id = Column(String, nullable=True, index=True)

    # Failure reason for REFUNDED or FAILED transactions
    reason = Column(Text, nullable=True)

    # Self-referencing key to link retry attempts to original failed transactions
    retry_of_ledger_id = Column(BaseMixin.id.type, ForeignKey('credit_ledger.id'), nullable=True, index=True)

    # Legacy description field (kept for backward compatibility)
    description = Column(Text, nullable=True)

    # Relationships
    organization = relationship("Organization")
    user = relationship("User")
    retry_of = relationship("CreditLedger", remote_side="CreditLedger.id")

    __table_args__ = (
        Index('idx_credit_ledger_org_status', 'organization_id', 'status'),
        Index('idx_credit_ledger_action_status', 'action_type', 'status'),
        Index('idx_credit_ledger_reference', 'reference_id'),
    )
