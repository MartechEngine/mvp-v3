"""Add idempotency_key to credit_purchases

Revision ID: 7a2b6d3a4c10
Revises: f8c711180213
Create Date: 2025-08-12 18:10:45.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7a2b6d3a4c10"
down_revision: Union[str, Sequence[str], None] = "f8c711180213"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema by adding idempotency_key to credit_purchases."""
    op.add_column(
        "credit_purchases",
        sa.Column("idempotency_key", sa.String(length=64), nullable=True),
    )
    # Unique index to enforce idempotency if key is provided
    op.create_index(
        "ux_credit_purchases_idempotency_key",
        "credit_purchases",
        ["idempotency_key"],
        unique=True,
    )


def downgrade() -> None:
    """Downgrade schema by removing idempotency_key from credit_purchases."""
    op.drop_index("ux_credit_purchases_idempotency_key", table_name="credit_purchases")
    op.drop_column("credit_purchases", "idempotency_key")
