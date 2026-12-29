"""Create rag traces table

Revision ID: b25fd9ebb0e4
Revises: e58cc94c67b5
Create Date: 2026-12-27 19:13:04.981522

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b25fd9ebb0e4'
down_revision: Union[str, Sequence[str], None] = 'e58cc94c67b5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the rag_traces table."""
    op.create_table(
        "rag_traces",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
            autoincrement=True,
        ),
        sa.Column("request_id", sa.Integer(), nullable=False),
        sa.Column("stage", sa.String(50), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("duration_ms", sa.Integer(), nullable=False),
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

    # Speed up trace lookup by request ID.
    op.create_index(
        "ix_rag_traces_request_id",
        "rag_traces",
        ["request_id"],
    )


def downgrade() -> None:
    """Remove the rag_traces table."""
    op.drop_index(
        "ix_rag_traces_request_id",
        table_name="rag_traces",
    )
    op.drop_table("rag_traces")