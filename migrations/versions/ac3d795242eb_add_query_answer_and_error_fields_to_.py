"""Add query answer and error fields to rag requests

Revision ID: ac3d795242eb
Revises: e5fc5cba95d6
Create Date: 2026-12-29 16:20:12.254766

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ac3d795242eb'
down_revision: Union[str, Sequence[str], None] = 'e5fc5cba95d6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "rag_requests",
        sa.Column("query", sa.Text(), nullable=True),
    )
    op.add_column(
        "rag_requests",
        sa.Column("answer", sa.Text(), nullable=True),
    )
    op.add_column(
        "rag_requests",
        sa.Column("error_message", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("rag_requests", "error_message")
    op.drop_column("rag_requests", "answer")
    op.drop_column("rag_requests", "query")
