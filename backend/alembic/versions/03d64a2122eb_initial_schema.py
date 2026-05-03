"""initial_schema

Revision ID: 03d64a2122eb
Revises:
Create Date: 2026-05-01 17:50:26.994406

"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "03d64a2122eb"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Crea tablas según SQLAlchemy Base (idempotente si ya existen)."""
    from app.core.database import Base
    from app.models.user import User, Patient, Triage  # noqa: F401

    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    from app.core.database import Base

    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
