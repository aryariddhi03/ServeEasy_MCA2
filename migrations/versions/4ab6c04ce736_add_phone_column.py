"""Add phone column to shopkeeper table

Revision ID: efgh5678
Revises: abcd1234  # This should match the revision ID of the migration that creates the service table
Create Date: 2025-04-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import text

# revision identifiers, used by Alembic.
revision = 'efgh5678'
down_revision = 'abcd1234'  # Update this to the correct previous revision ID
branch_labels = None
depends_on = None

def upgrade():
    # Use batch mode for SQLite to avoid OperationalError
    with op.batch_alter_table('shopkeeper', schema=None) as batch_op:
        # Check if the column already exists before adding it
        if not column_exists('shopkeeper', 'phone'):
            batch_op.add_column(sa.Column('phone', sa.String(length=15), nullable=True))
        
        # Remove the unique constraint
        # batch_op.create_unique_constraint('uq_shopkeeper_phone', ['phone'])

def downgrade():
    with op.batch_alter_table('shopkeeper', schema=None) as batch_op:
        # Drop the unique constraint if it exists
        # batch_op.drop_constraint('uq_shopkeeper_phone', type_='unique')
        
        # Drop the phone column
        batch_op.drop_column('phone')

def column_exists(table_name, column_name):
    """Check if a column exists in a given table."""
    conn = op.get_bind()
    result = conn.execute(text(f"PRAGMA table_info({table_name})"))
    return any(col[1] == column_name for col in result.fetchall())