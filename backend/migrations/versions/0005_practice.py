"""Append-only history for progress, including repeat attempts."""
from alembic import op
import sqlalchemy as sa

revision = "0005_practice"
down_revision = "0004_merge_language_heads"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "practice_attempts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("language", sa.String(2), nullable=False),
        sa.Column("exercise_id", sa.Integer, nullable=False),
        sa.Column("correct", sa.Boolean, nullable=False),
        sa.Column("seconds", sa.Integer, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_practice_owner", "practice_attempts", ["user_id", "language", "id"])


def downgrade():
    op.drop_table("practice_attempts")
