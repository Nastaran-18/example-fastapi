"""add content column to post table

Revision ID: 9a46900eedf0
Revises: c108d7aeb3aa
Create Date: 2026-07-06 13:04:58.681830

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9a46900eedf0'
down_revision: Union[str, Sequence[str], None] = 'c108d7aeb3aa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('posts', sa.Column('content', sa.String(), nullable=False))
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts', 'content')
    pass
