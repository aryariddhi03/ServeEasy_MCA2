# f2e9440da9dc_recreating_database.py
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

# revision identifiers, used by Alembic.
revision = 'f2e9440da9dc'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Get the current database inspector
    bind = op.get_bind()
    inspector = inspect(bind)

    # Check if the _alembic_tmp_customer table exists
    if '_alembic_tmp_customer' in inspector.get_table_names():
        op.drop_table('_alembic_tmp_customer')
    else:
        print("Table '_alembic_tmp_customer' does not exist, skipping drop.")
    
    # Add any other migration operations here as needed, for example:
    # op.create_table(
    #     'new_table',
    #     sa.Column('id', sa.Integer(), primary_key=True),
    #     sa.Column('name', sa.String(255), nullable=False),
    #     # More columns...
    # )
    

def downgrade():
    # Downgrade logic (if necessary)
    pass
