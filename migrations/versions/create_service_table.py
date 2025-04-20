"""Create service table

Revision ID: abcd1234
Revises: None  # This is the first migration, so it has no previous revision
Create Date: 2025-04-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'abcd1234'
down_revision = None  # This is the first migration
branch_labels = None
depends_on = None

def upgrade():
    # Create the service table
    op.create_table(
        'service',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('price', sa.Float, nullable=False),
        sa.Column('shopkeeper_id', sa.Integer, sa.ForeignKey('shopkeeper.id'), nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now())
    )

def downgrade():
    # Drop the service table
    op.drop_table('service')