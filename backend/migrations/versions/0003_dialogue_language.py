"""Store the learning language of each dialogue."""

import sqlalchemy as sa
from alembic import op


revision = "0003_dialogue_language"
down_revision = "0002_dialogue_projects"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The English default also applies to rows created before this migration.
    # Add the constraint inline to avoid rebuilding the parent of messages.
    op.add_column(
        "dialogues",
        sa.Column(
            "language", sa.String(2),
            sa.CheckConstraint(
                "language IN ('ru', 'en', 'es')", name="ck_dialogues_language"
            ),
            nullable=False, server_default="en",
        ),
    )


def downgrade() -> None:
    op.drop_column("dialogues", "language")
