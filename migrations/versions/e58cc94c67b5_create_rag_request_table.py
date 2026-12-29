"""create rag request table

Revision ID: e58cc94c67b5
Revises: 52796039aa62
Create Date: 2026-12-27 18:41:37.066562
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e58cc94c67b5"
down_revision: Union[str, Sequence[str], None] = "52796039aa62"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the rag_requests table."""
    op.create_table(
        "rag_requests",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("answer_source", sa.String(30), nullable=True),
        sa.Column("response_time_ms", sa.Integer(), nullable=True),
        sa.Column("failed_stage", sa.String(50), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    # Make date-based queries faster.
    op.create_index(
        "ix_rag_requests_created_at",
        "rag_requests",
        ["created_at"],
    )


def downgrade() -> None:
    """Remove the rag_requests table."""
    op.drop_index(
        "ix_rag_requests_created_at",
        table_name="rag_requests",
    )
    op.drop_table("rag_requests")