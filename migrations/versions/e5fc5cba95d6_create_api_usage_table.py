"""create api usage table

Revision ID: e5fc5cba95d6
Revises: b25fd9ebb0e4
Create Date: 2026-12-29 13:38:01.014756

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e5fc5cba95d6'
down_revision: Union[str, Sequence[str], None] = 'b25fd9ebb0e4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the api_usage table."""
    op.create_table(
        "api_usage",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
            autoincrement=True,
        ),
        sa.Column("request_id", sa.Integer(), nullable=False),
        sa.Column("provider", sa.String(30), nullable=False),
        sa.Column("operation", sa.String(50), nullable=False),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["request_id"],
            ["rag_requests.id"],
            ondelete="CASCADE",
        ),
    )

    # Speed up request and date-based queries.
    op.create_index("ix_api_usage_request_id", "api_usage", ["request_id"])
    op.create_index("ix_api_usage_created_at", "api_usage", ["created_at"])


def downgrade() -> None:
    """Remove the api_usage table."""
    op.drop_index("ix_api_usage_created_at", table_name="api_usage")
    op.drop_index("ix_api_usage_request_id", table_name="api_usage")
    op.drop_table("api_usage")
