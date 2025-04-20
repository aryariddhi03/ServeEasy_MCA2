"""Create good table

Revision ID: 76cd92a315a9
Revises: efgh5678
Create Date: 2025-04-15 23:37:34.424352
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision = '76cd92a315a9'
down_revision = 'efgh5678'
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    inspector = inspect(conn)

    # Create 'good' table only if it doesn't exist
    if not inspector.has_table('good'):
        op.create_table('good',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('name', sa.String(length=100), nullable=False),
            sa.Column('description', sa.String(length=255), nullable=True),
            sa.Column('price', sa.Float(), nullable=False),
            sa.Column('shopkeeper_id', sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(['shopkeeper_id'], ['shopkeeper.id']),
            sa.PrimaryKeyConstraint('id')
        )

    # Drop temporary tables only if they exist
    tmp_tables = ['_alembic_tmp_shopkeeper', '_alembic_tmp_service', '_alembic_tmp_customer']
    for tmp_table in tmp_tables:
        if inspector.has_table(tmp_table):
            op.drop_table(tmp_table)

    # Alter service table
    with op.batch_alter_table('service', schema=None) as batch_op:
        batch_op.alter_column('name',
            existing_type=sa.VARCHAR(length=255),
            type_=sa.String(length=100),
            existing_nullable=False)
        batch_op.alter_column('description',
            existing_type=sa.TEXT(),
            type_=sa.String(length=255),
            existing_nullable=True)
        batch_op.drop_column('created_at')
        batch_op.drop_column('updated_at')

    # Add unique constraint on shopkeeper's aadhar number
    with op.batch_alter_table('shopkeeper', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_shopkeeper_aadhar_number', ['aadhar_number'])


def downgrade():
    conn = op.get_bind()
    inspector = inspect(conn)

    # Remove unique constraint
    with op.batch_alter_table('shopkeeper', schema=None) as batch_op:
        batch_op.drop_constraint('uq_shopkeeper_aadhar_number', type_='unique')

    # Revert service table changes
    with op.batch_alter_table('service', schema=None) as batch_op:
        batch_op.add_column(sa.Column('updated_at', sa.DATETIME(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=True))
        batch_op.add_column(sa.Column('created_at', sa.DATETIME(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=True))
        batch_op.alter_column('description',
            existing_type=sa.String(length=255),
            type_=sa.TEXT(),
            existing_nullable=True)
        batch_op.alter_column('name',
            existing_type=sa.String(length=100),
            type_=sa.VARCHAR(length=255),
            existing_nullable=False)

    # Recreate the dropped temporary shopkeeper table if needed
    op.create_table('_alembic_tmp_shopkeeper',
        sa.Column('id', sa.INTEGER(), nullable=False),
        sa.Column('name', sa.VARCHAR(length=100), nullable=False),
        sa.Column('email', sa.VARCHAR(length=100), nullable=False),
        sa.Column('password', sa.VARCHAR(length=255), nullable=False),
        sa.Column('phone', sa.VARCHAR(length=15), nullable=True),
        sa.Column('address', sa.VARCHAR(length=255), nullable=True),
        sa.Column('aadhar_number', sa.VARCHAR(length=12), nullable=False),
        sa.Column('is_verified', sa.BOOLEAN(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('phone', name='uq_shopkeeper_phone')
    )

    # Drop the 'good' table
    op.drop_table('good')
