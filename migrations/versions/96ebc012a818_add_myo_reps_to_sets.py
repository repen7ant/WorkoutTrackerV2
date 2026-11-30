"""add myo reps to sets

Добор после короткой паузы: 100x8~2 — 8 повторов, пауза, ещё 2. Бывает только
у подхода на повторы.

Revision ID: 96ebc012a818
Revises: e870a217200b
Create Date: 2026-11-30 17:04:17.206321

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "96ebc012a818"
down_revision: str | Sequence[str] | None = "e870a217200b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("sets", sa.Column("myo_reps", sa.SmallInteger(), nullable=True))
    op.create_check_constraint(
        "sets_myo_needs_reps_check", "sets", "myo_reps IS NULL OR reps IS NOT NULL"
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Добор в старой схеме хранить негде, а молча терять его нельзя.
    myo = (
        op.get_bind()
        .execute(sa.text("SELECT count(*) FROM sets WHERE myo_reps IS NOT NULL"))
        .scalar_one()
    )
    if myo:
        raise RuntimeError(
            f"{myo} myo sets in the log; the previous schema cannot store them"
        )

    op.drop_constraint("sets_myo_needs_reps_check", "sets", type_="check")
    op.drop_column("sets", "myo_reps")
