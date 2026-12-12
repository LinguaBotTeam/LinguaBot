"""Store test results per learning language (ru, en, es).

Existing rows were all English, so the column is backfilled with 'en'
through its server default.
"""

from alembic import op
import sqlalchemy as sa


revision = "0003_test_results_language"
down_revision = "0002_dialogue_projects"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "test_results",
        sa.Column(
            "language", sa.String(length=2), nullable=False, server_default="en"
        ),
    )
    op.create_index("ix_test_results_language", "test_results", ["language"])


def downgrade() -> None:
    op.drop_index("ix_test_results_language", table_name="test_results")
    op.drop_column("test_results", "language")
