from alembic import op
from sqlalchemy.engine import Connection

from app.models import Base

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    connection = op.get_bind()
    if isinstance(connection, Connection):
        Base.metadata.create_all(bind=connection)
    else:
        connection.run_sync(Base.metadata.create_all)


def downgrade() -> None:
    connection = op.get_bind()
    if isinstance(connection, Connection):
        Base.metadata.drop_all(bind=connection)
    else:
        connection.run_sync(Base.metadata.drop_all)
