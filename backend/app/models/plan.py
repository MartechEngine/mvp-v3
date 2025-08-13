import enum
from sqlalchemy import Column, Integer, String, Numeric, Boolean, Enum

from app.models.base import Base, BaseMixin


class PlanTier(str, enum.Enum):
    FREE = "FREE"
    PAID = "PAID"


class Plan(Base, BaseMixin):
    __tablename__ = 'plans'

    name = Column(String, nullable=False, unique=True)  # e.g., "Free Trial", "Pro Plan"
    tier = Column(Enum(PlanTier), nullable=False, default=PlanTier.FREE)

    price_monthly = Column(Numeric(10, 2), nullable=False, default=0.00)
    currency = Column(String(3), nullable=False, default='USD')

    # Business logic fields
    allowed_projects = Column(Integer, nullable=False, default=1)
    monthly_credits = Column(Integer, nullable=False, default=500)
    can_purchase_credits = Column(Boolean, default=False, nullable=False)
