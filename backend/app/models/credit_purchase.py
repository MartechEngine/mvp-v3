import enum
from sqlalchemy import Column, String, ForeignKey, Numeric, Integer, Enum
from sqlalchemy.orm import relationship

from app.models.base import Base, BaseMixin


class PurchaseStatus(str, enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class CreditPurchase(Base, BaseMixin):
    __tablename__ = 'credit_purchases'

    organization_id = Column(BaseMixin.id.type, ForeignKey('organizations.id', ondelete="CASCADE"), nullable=False)
    user_id = Column(BaseMixin.id.type, ForeignKey('users.id', ondelete="SET NULL"), nullable=True)

    # Idempotency key provided by client to deduplicate purchase requests
    idempotency_key = Column(String(64), nullable=True, unique=True, index=True)

    # External ID from payment provider (e.g., Razorpay)
    provider_order_id = Column(String, nullable=True, unique=True)

    status = Column(Enum(PurchaseStatus), nullable=False, default=PurchaseStatus.PENDING)
    amount_paid = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), nullable=False, default='USD')
    credits_granted = Column(Integer, nullable=False)

    organization = relationship("Organization")
    user = relationship("User")
