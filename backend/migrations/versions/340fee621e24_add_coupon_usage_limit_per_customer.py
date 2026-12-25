
"""add coupon usage limit per customer

Revision ID: 340fee621e24
Revises: 6fe1405a3603
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '340fee621e24'
down_revision: Union[str, Sequence[str], None] = '6fe1405a3603'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'coupons',
        sa.Column(
            'usage_limit_per_customer',
            sa.Integer(),
            nullable=False,
            server_default=sa.text('1')
        )
    )

    op.alter_column(
        'coupons',
        'usage_limit_per_customer',
        server_default=None
    )


def downgrade() -> None:
    op.drop_column(
        'coupons',
        'usage_limit_per_customer'
    )
