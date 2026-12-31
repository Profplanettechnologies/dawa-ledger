"""mark the fridge medicines

Revision ID: 3f9a1c58e27d
Revises: b6e0d2c47a15
Create Date: 2026-12-31 07:01:29.691328

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3f9a1c58e27d'
down_revision = 'b6e0d2c47a15'
branch_labels = None
depends_on = None


def upgrade():
    # insulin and oxytocin are stored at 2 to 8 degrees C
    op.execute(sa.text(
        "UPDATE medicines SET needs_fridge = true"
        " WHERE code IN ('INS-SOL', 'OXY-10')"))


def downgrade():
    op.execute(sa.text(
        "UPDATE medicines SET needs_fridge = false"
        " WHERE code IN ('INS-SOL', 'OXY-10')"))
